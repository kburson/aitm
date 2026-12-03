"""Native filesystem operations for exact TIA snapshots."""

import ctypes
import errno
import os
import platform
import shutil
import stat
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Protocol


class SnapshotUncertain(Exception):
    """An exact observation could not be established."""

    def __init__(self, mode: str, reason: str):
        self.mode = mode
        self.reason = reason
        super().__init__(f"{mode}: {reason}")


def _check_path(path: bytes, mode: str) -> None:
    if (
        not isinstance(path, bytes)
        or b"\0" in path
        or any(part.lower() in (b"", b".", b"..", b".git") for part in path.split(b"/"))
    ):
        raise SnapshotUncertain(mode, "unsafe_path")


class Refusal(Exception):
    """An exact local observation could not be established."""


def _checked(condition, detail):
    if not condition:
        raise Refusal(detail)


def _witness(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev,
        info.st_ino,
        info.st_mode,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


@dataclass(frozen=True)
class _LocalFile:
    mode: str
    data: bytes
    witness: tuple[int, ...]


class _CheckedTree:
    """Read by exact directory-entry spelling beneath a pinned descriptor."""

    def __init__(self, root: Path, fd: int, entry_limit: int, byte_limit: int):
        self.root = root
        self.fd = fd
        self.entry_limit = entry_limit
        self.byte_limit = byte_limit
        self.names: dict[tuple[int, ...], frozenset[bytes]] = {}
        self.accessed: dict[bytes, tuple[int, ...] | None] = {}

    def check_root(self) -> None:
        by_name = self.root.stat(follow_symlinks=False)
        if not os.path.samestat(by_name, os.fstat(self.fd)):
            raise SnapshotUncertain("local", "observation_drift")

    def _names(self, directory: int) -> frozenset[bytes]:
        witness = _witness(os.fstat(directory))
        if witness not in self.names:
            names = frozenset(map(os.fsencode, os.listdir(directory)))
            if _witness(os.fstat(directory)) != witness:
                raise SnapshotUncertain("local", "observation_drift")
            if len(names) > self.entry_limit:
                raise SnapshotUncertain("local", "output_limit")
            self.names[witness] = names
        return self.names[witness]

    def _stat(self, directory: int, name: bytes) -> os.stat_result | None:
        exact = name in self._names(directory)
        try:
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            if exact:
                raise SnapshotUncertain("local", "observation_drift") from None
            return None
        if not exact:
            raise SnapshotUncertain("local", "unsafe_path")
        return info

    @contextmanager
    def _directory(self, path: bytes):
        with ExitStack() as stack:
            parent = self.fd
            guards = []
            prefix = b""
            for name in path.split(b"/") if path else ():
                prefix = prefix + b"/" + name if prefix else name
                info = self._stat(parent, name)
                if info is None:
                    self._remember(prefix, None)
                    parent = None
                    break
                witness = _witness(info)
                self._remember(prefix, witness)
                guards.append((parent, name, witness))
                if stat.S_ISREG(info.st_mode):
                    parent = None
                    break
                if not stat.S_ISDIR(info.st_mode):
                    raise SnapshotUncertain("local", "unsafe_path")
                child = os.open(
                    name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent
                )
                stack.callback(os.close, child)
                if _witness(os.fstat(child)) != witness:
                    raise SnapshotUncertain("local", "observation_drift")
                parent = child
            yield parent
            for directory, name, witness in guards:
                current = self._stat(directory, name)
                if current is None or _witness(current) != witness:
                    raise SnapshotUncertain("local", "observation_drift")

    def _remember(self, path: bytes, witness: tuple[int, ...] | None) -> None:
        if path in self.accessed and self.accessed[path] != witness:
            raise SnapshotUncertain("local", "observation_drift")
        self.accessed[path] = witness

    def read(self, path: bytes) -> _LocalFile | None:
        _check_path(path, "local")
        parent, _, name = path.rpartition(b"/")
        with self._directory(parent) as directory:
            if directory is None:
                return None
            info = self._stat(directory, name)
            if info is None:
                return None
            witness = _witness(info)
            if stat.S_ISLNK(info.st_mode):
                data = os.readlink(name, dir_fd=directory)
                mode = "120000"
            elif stat.S_ISREG(info.st_mode):
                mode = "100755" if info.st_mode & stat.S_IXUSR else "100644"
                if info.st_size > self.byte_limit:
                    raise SnapshotUncertain("local", "output_limit")
                descriptor = os.open(
                    name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
                )
                with os.fdopen(descriptor, "rb") as stream:
                    if _witness(os.fstat(descriptor)) != witness:
                        raise SnapshotUncertain("local", "observation_drift")
                    data = stream.read(info.st_size + 1)
                    if (
                        len(data) != info.st_size
                        or _witness(os.fstat(descriptor)) != witness
                    ):
                        raise SnapshotUncertain("local", "observation_drift")
            elif stat.S_ISDIR(info.st_mode):
                mode, data = "040000", b""
                self._remember(path, witness)
            else:
                raise SnapshotUncertain("local", "unsupported_object")
            current = self._stat(directory, name)
            if current is None or _witness(current) != witness:
                raise SnapshotUncertain("local", "observation_drift")
            return _LocalFile(mode, data, witness)

    def catalog(
        self, pruned: set[bytes], covered: set[bytes]
    ) -> tuple[tuple[bytes, tuple[int, ...]], ...]:
        """Check membership and find every directory with consulted ignore rules."""
        remaining = set(pruned)
        visited = {}
        pending = [b""]
        total = 0
        while pending:
            path = pending.pop()
            with self._directory(path) as directory:
                if directory is None:
                    raise SnapshotUncertain("local", "observation_drift")
                witness = _witness(os.fstat(directory))
                visited[path] = witness
                for name in self._names(directory):
                    if not path and name == b".git":
                        continue
                    child = path + b"/" + name if path else name
                    _check_path(child, "local")
                    info = self._stat(directory, name)
                    if info is None:
                        raise SnapshotUncertain("local", "observation_drift")
                    total += 1
                    if total > self.entry_limit:
                        raise SnapshotUncertain("local", "output_limit")
                    if stat.S_ISDIR(info.st_mode):
                        if child in pruned:
                            remaining.remove(child)
                        else:
                            pending.append(child)
                    elif child not in covered:
                        if not (
                            stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)
                        ):
                            raise SnapshotUncertain("local", "unsupported_object")
                        raise SnapshotUncertain("local", "observation_drift")
                if _witness(os.fstat(directory)) != witness:
                    raise SnapshotUncertain("local", "observation_drift")
        if remaining:
            raise SnapshotUncertain("local", "observation_drift")
        return tuple(sorted(visited.items()))


def _link_destination(path, data, directories, files):
    _checked(
        bool(data) and b"\0" not in data and not data.startswith(b"/"),
        "copy: unsupported symlink target",
    )
    parts = path.split(b"/")[:-1]
    tokens = data.split(b"/")
    for index, token in enumerate(tokens):
        if token == b"..":
            _checked(parts, "copy: symlink escapes the snapshot")
            parts.pop()
        elif token != b".":
            _check_path(token, "local")
            parts.append(token)
        if parts and index < len(tokens) - 1:
            _checked(
                b"/".join(parts) in directories,
                "copy: symlink traverses an unobserved directory",
            )
    _checked(b"/".join(parts) in files, "copy: symlink has no observed regular target")


@dataclass(frozen=True)
class _Copy:
    root: Path
    identity: os.stat_result
    directories: frozenset[bytes]
    entries: dict[bytes, tuple[str, str]]

    def check_root(self):
        observed = self.root.lstat()
        _checked(
            stat.S_ISDIR(observed.st_mode)
            and os.path.samestat(self.identity, observed),
            "copy-drift: materialized source root changed",
        )

    def verify(self):
        directories = set()
        entries = {}
        try:
            self.check_root()
            for directory, children, files in os.walk(
                self.root, followlinks=False, onerror=_walk_error
            ):
                parent = Path(directory)
                if parent != self.root:
                    directories.add(
                        os.fsencode(parent.relative_to(self.root).as_posix())
                    )
                for name in (*children, *files):
                    path = parent / name
                    raw = os.fsencode(path.relative_to(self.root).as_posix())
                    mode = path.lstat().st_mode
                    if stat.S_ISDIR(mode):
                        continue
                    if stat.S_ISLNK(mode):
                        entries[raw] = (
                            "120000",
                            _digest(os.fsencode(os.readlink(path))),
                        )
                    else:
                        _checked(stat.S_ISREG(mode), "copy-drift: non-regular source")
                        flag = "100755" if mode & stat.S_IXUSR else "100644"
                        entries[raw] = (flag, _digest(path.read_bytes()))
            self.check_root()
        except OSError as error:
            raise Refusal("copy-drift: cannot read materialized source") from error
        _checked(
            directories == self.directories and entries == self.entries,
            "copy-drift: materialized source changed",
        )


def _walk_error(error):
    raise error


def _digest(data: bytes) -> str:
    return sha256(data).hexdigest()


class _SourceEntry(Protocol):
    @property
    def path(self) -> bytes: ...
    @property
    def mode(self) -> str: ...


class _Source(Protocol):
    @property
    def entries(self) -> Iterable[_SourceEntry]: ...

    def read_content(self, path: bytes) -> bytes: ...


class SnapshotFilesystem:
    def probe_capabilities(self, private: Path) -> None:
        """Qualify private mode bits, no-follow and atomic no-replace on this host."""
        host = platform.system()
        _checked(host in {"Linux", "Darwin"}, "capability: unsupported host")
        nofollow = getattr(os, "O_NOFOLLOW", None)
        _checked(nofollow is not None, "capability: O_NOFOLLOW is unavailable")
        with tempfile.TemporaryDirectory(dir=private) as directory:
            probe = Path(directory)
            fd = os.open(probe, os.O_RDONLY | os.O_DIRECTORY | nofollow)
            try:
                mode = os.fstat(fd)
                _checked(
                    mode.st_uid == os.geteuid() and stat.S_IMODE(mode.st_mode) == 0o700,
                    "capability: private directory mode bits are unavailable",
                )
                source = os.open(
                    "source",
                    os.O_CREAT | os.O_EXCL | os.O_WRONLY | nofollow,
                    0o600,
                    dir_fd=fd,
                )
                try:
                    _checked(
                        stat.S_IMODE(os.fstat(source).st_mode) == 0o600,
                        "capability: private file mode bits are unavailable",
                    )
                finally:
                    os.close(source)
                os.symlink("source", "link", dir_fd=fd)
                try:
                    opened = os.open("link", os.O_RDONLY | nofollow, dir_fd=fd)
                except OSError as error:
                    _checked(
                        error.errno == errno.ELOOP,
                        "capability: O_NOFOLLOW probe failed",
                    )
                else:
                    os.close(opened)
                    raise Refusal("capability: O_NOFOLLOW followed a symlink")
                self._probe_exclusive_rename(probe, fd, host=host)
            finally:
                os.close(fd)

    @staticmethod
    def _probe_exclusive_rename(probe: Path, fd: int, *, host: str) -> None:
        linux = host == "Linux"
        symbol = "renameat2" if linux else "renameatx_np"
        rename = getattr(ctypes.CDLL(None, use_errno=True), symbol, None)
        _checked(rename is not None, "capability: exclusive rename is unavailable")
        rename.argtypes = [
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_uint,
        ]
        rename.restype = ctypes.c_int
        flags = 0x1 if linux else 0x4  # RENAME_NOREPLACE / RENAME_EXCL
        (probe / "destination").write_bytes(b"existing")
        _checked(
            rename(fd, b"source", fd, b"destination", flags) == -1
            and ctypes.get_errno() == errno.EEXIST
            and (probe / "destination").read_bytes() == b"existing",
            "capability: exclusive rename did not protect an existing destination",
        )
        (probe / "destination").unlink()
        _checked(
            rename(fd, b"source", fd, b"destination", flags) == 0
            and not (probe / "source").exists()
            and (probe / "destination").is_file(),
            "capability: exclusive rename did not publish",
        )

    @contextmanager
    def checked_tree(
        self,
        root: Path,
        *,
        entry_limit: int = 200_000,
        byte_limit: int = 128 * 1024 * 1024,
    ) -> Iterator[_CheckedTree]:
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            yield _CheckedTree(root, fd, entry_limit, byte_limit)
        finally:
            os.close(fd)

    def read_verified(self, copy: _Copy, paths: Iterable[str]) -> dict[str, bytes]:
        """Read exact regular files from the bound materialized snapshot."""
        data = {}
        with self.checked_tree(copy.root) as tree:
            _checked(
                os.path.samestat(copy.identity, os.fstat(tree.fd)),
                "copy-drift: materialized source root changed",
            )
            for path in paths:
                raw = os.fsencode(path)
                expected = copy.entries.get(raw)
                _checked(
                    expected is not None and expected[0] in {"100644", "100755"},
                    "copy-drift: control path is not a regular snapshot entry",
                )
                actual = tree.read(raw)
                _checked(
                    actual is not None
                    and (actual.mode, _digest(actual.data)) == expected,
                    "copy-drift: materialized control changed",
                )
                data[path] = actual.data
            tree.check_root()
        return data

    def freeze(self, snapshot: _Source, root: Path) -> _Copy:
        directories = set()
        regular = set()
        links = {}
        modes = {}
        for entry in snapshot.entries:
            raw = entry.path
            _check_path(raw, "local")
            _checked(raw not in modes, "copy: duplicate source path")
            _checked(
                entry.mode in {"100644", "100755", "120000"},
                "copy: unsupported source mode",
            )
            raw.decode("utf-8")
            modes[raw] = entry.mode
            parents = raw.split(b"/")[:-1]
            directories.update(
                b"/".join(parents[:index]) for index in range(1, len(parents) + 1)
            )
            if entry.mode == "120000":
                links[raw] = snapshot.read_content(raw)
            else:
                regular.add(raw)
        _checked(not (directories & modes.keys()), "copy: source paths overlap")
        for raw, data in links.items():
            _link_destination(raw, data, directories, regular)

        root.mkdir(mode=0o700)
        copy = _Copy(root, root.lstat(), frozenset(directories), {})
        complete = False
        try:
            for raw, mode in modes.items():
                data = links[raw] if raw in links else snapshot.read_content(raw)
                path = root / raw.decode("utf-8")
                path.parent.mkdir(parents=True, exist_ok=True)
                if mode == "120000":
                    path.symlink_to(os.fsdecode(data))
                else:
                    with path.open("xb") as stream:
                        stream.write(data)
                    path.chmod(0o755 if mode == "100755" else 0o644)
                copy.entries[raw] = (mode, _digest(data))
            copy.verify()
            complete = True
            return copy
        finally:
            if not complete:
                # Clean up only the materialization still bound to this root.
                copy.check_root()
                shutil.rmtree(root)
