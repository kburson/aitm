"""Native scratch custody for TIA's local pytest runtime."""

import os
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir

from .filesystem import SnapshotFilesystem, SnapshotUncertain, _checked


@dataclass(frozen=True)
class InvocationFiles:
    root: Path
    identity: os.stat_result
    private: Path | None

    @property
    def receipt(self) -> Path:
        return self.root / "receipt.json"


_SCRATCH_OUTSIDE_CHECKOUT = "runtime: temporary directory must be outside the checkout"


class RuntimeFilesystem:
    def __init__(self, snapshots: SnapshotFilesystem):
        self._snapshots = snapshots

    @contextmanager
    def scratch(
        self,
        checkout: Path,
        *,
        prefix: str = "aitm-tia-local-",
        checkout_error: str = _SCRATCH_OUTSIDE_CHECKOUT,
    ) -> Iterator[Path]:
        # Keep unrelated activity in shared temporary storage away from the
        # ancestors used by native custody fixtures.
        cache = Path.home() / "Library/Caches"
        root = (cache if cache.is_dir() else Path(gettempdir())).resolve()
        _checked(
            not root.is_relative_to(checkout),
            checkout_error,
        )
        with TemporaryDirectory(prefix=prefix, dir=root) as path:
            yield Path(path)

    def create_runtime(self, directory: Path) -> None:
        directory.mkdir(mode=0o700)

    def link_pytest_caches(
        self, root: Path, directory: Path, product: Path
    ) -> dict[bytes, tuple[str, str]]:
        entries = {}
        for name, source in (("repo", root), ("product", root / product)):
            cache = source / ".pytest_cache"
            if source.is_dir() and not os.path.lexists(cache):
                scratch = directory / f"pytest-cache-{name}"
                scratch.mkdir(mode=0o700)
                destination = os.path.relpath(scratch, source)
                cache.symlink_to(destination, target_is_directory=True)
                path = os.fsencode(cache.relative_to(root).as_posix())
                entries[path] = ("120000", sha256(os.fsencode(destination)).hexdigest())
        return entries

    def uv_cache_directory(
        self, cache: Path, directory: Path, source: Path, checkout: Path
    ) -> Path:
        selected = cache.resolve()
        if selected.is_relative_to(checkout) or selected.is_relative_to(source):
            return directory / "uv-cache"
        return selected

    def stage_observer(
        self, source: Path, path: Path, directory: Path
    ) -> tuple[Path, bytes]:
        raw = self._read_regular(source, path)
        if raw is None:
            raise OSError("runtime: cannot read bound pytest observer")
        observer = directory / "observer" / "pytest_evidence.py"
        observer.parent.mkdir(mode=0o700)
        with observer.open("xb") as stream:
            stream.write(raw)
        return observer, raw

    def observer_bytes(self, directory: Path, observer: Path) -> bytes | None:
        return self._read_regular(directory, observer.relative_to(directory))

    def start_invocation(
        self, directory: Path, profile: str, *, collect: bool, private_temp: bool
    ) -> InvocationFiles:
        if not profile or Path(profile).name != profile or profile == "..":
            raise OSError("runtime: invalid pytest profile directory")
        phase = "collect-" if collect else "run-"
        task = directory / phase / profile
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        with ExitStack() as cleanup:
            root = os.open(directory, flags)
            cleanup.callback(os.close, root)
            try:
                os.mkdir(phase, 0o700, dir_fd=root)
            except FileExistsError:
                pass
            parent = os.open(phase, flags, dir_fd=root)
            cleanup.callback(os.close, parent)
            os.mkdir(profile, 0o700, dir_fd=parent)
            descriptor = os.open(profile, flags, dir_fd=parent)
            cleanup.callback(os.close, descriptor)
            private = None
            if private_temp:
                os.mkdir("temp", 0o700, dir_fd=descriptor)
                private = task / "temp"
            return InvocationFiles(task, os.fstat(descriptor), private)

    def read_receipt(self, invocation: InvocationFiles) -> bytes | None:
        return self._read_regular(
            invocation.root, Path(invocation.receipt.name), identity=invocation.identity
        )

    def _read_regular(
        self, root: Path, path: Path, *, identity: os.stat_result | None = None
    ) -> bytes | None:
        try:
            with self._snapshots.checked_tree(root) as tree:
                if identity is not None and not os.path.samestat(
                    identity, os.fstat(tree.fd)
                ):
                    return None
                observed = tree.read(os.fsencode(path.as_posix()))
                tree.check_root()
        except (OSError, SnapshotUncertain):
            return None
        if observed is None or observed.mode not in {"100644", "100755"}:
            return None
        return observed.data
