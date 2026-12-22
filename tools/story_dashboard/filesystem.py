"""Native filesystem operations for dashboard artifacts and selected inputs."""

import hashlib
import os
import secrets
import stat
from collections.abc import Callable, Mapping
from contextlib import ExitStack
from pathlib import Path


class DashboardFilesystem:
    def external_anchor(self, path: Path) -> tuple[Path, Path]:
        target = path.expanduser().resolve()
        ancestry = (target, *target.parents)
        for parent in ancestry:
            marker = parent / ".git"
            if marker.exists() or marker.is_symlink():
                raise ValueError("output must be outside any Git worktree")
        return target, next(parent for parent in ancestry if parent.is_dir())

    def load_utf8(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def read_prospective(self, path: Path, maximum: int) -> bytes:
        """Read bounded evidence bytes without following a leaf or blocking on a pipe."""
        with os.fdopen(
            os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb"
        ) as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > maximum:
                raise ValueError("expected a bounded regular local file")
            return handle.read(maximum + 1)

    def render_paths(
        self, source: Path, destination: Path, authorize: Callable[[Path], Path]
    ) -> tuple[Path, Path]:
        source = source.expanduser().resolve()
        if destination.expanduser().is_symlink():
            raise ValueError("dashboard output must be an exact regular file")
        target = authorize(destination)
        if source == target or (target.exists() and target.samefile(source)):
            raise ValueError("dashboard output cannot replace its input snapshot")
        return source, target

    def _check_directory(
        self, fd: int, directory: Path, authorize: Callable[[Path], Path]
    ) -> None:
        if authorize(directory) != directory or not os.path.samestat(
            os.fstat(fd), directory.stat(follow_symlinks=False)
        ):
            raise ValueError("output directory changed during validation")

    def _artifact(self, fd: int, name: str) -> os.stat_result | None:
        try:
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            return None
        if not stat.S_ISREG(info.st_mode) or name not in os.listdir(fd):
            raise ValueError(
                "snapshot and validation destinations must be exact regular files"
            )
        return info

    def _stage(self, directory: int, data: bytes) -> str:
        name = self._temporary_name()
        fd = os.open(
            name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
        except BaseException:
            self._unlink(directory, name)
            raise
        return name

    @staticmethod
    def _temporary_name() -> str:
        return f".story-dashboard-{secrets.token_hex(16)}.tmp"

    @staticmethod
    def _unlink(fd: int, name: str) -> None:
        try:
            os.unlink(name, dir_fd=fd)
        except FileNotFoundError:
            pass

    def publish(
        self,
        directory: Path,
        artifacts: Mapping[str, bytes],
        authorize: Callable[[Path], Path],
        *,
        create_directory: bool = True,
    ) -> None:
        """Stage the set, then publish each artifact with a directory-relative rename."""
        directory = authorize(directory)
        for name in artifacts:
            if not name or name in {".", ".."} or Path(name).name != name:
                raise ValueError("output artifacts require a single filename")
            if authorize(directory / name) != directory / name:
                raise ValueError(
                    "snapshot and validation destinations must be exact regular files"
                )
        if create_directory:
            directory.mkdir(parents=True, exist_ok=True)
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        with ExitStack() as cleanup:
            cleanup.callback(os.close, fd)
            self._check_directory(fd, directory, authorize)
            originals = {name: self._artifact(fd, name) for name in artifacts}
            staged = {}
            backups = {}
            for name, data in artifacts.items():
                temp = self._stage(fd, data)
                cleanup.callback(self._unlink, fd, temp)
                staged[name] = temp
                if originals[name] is not None:
                    backup = self._temporary_name()
                    os.link(
                        name,
                        backup,
                        src_dir_fd=fd,
                        dst_dir_fd=fd,
                        follow_symlinks=False,
                    )
                    cleanup.callback(self._unlink, fd, backup)
                    backups[name] = backup
            for name, original in originals.items():
                current = self._artifact(fd, name)
                if (original is None) != (current is None) or (
                    original is not None and not os.path.samestat(original, current)
                ):
                    raise ValueError("output artifact changed during validation")
            self._check_directory(fd, directory, authorize)
            published = {}
            try:
                for name, temp in staged.items():
                    expected = os.stat(temp, dir_fd=fd, follow_symlinks=False)
                    os.replace(temp, name, src_dir_fd=fd, dst_dir_fd=fd)
                    published[name] = expected
                self._check_directory(fd, directory, authorize)
            except Exception as publication_error:
                rollback_error = None
                for name, expected in reversed(published.items()):
                    try:
                        current = self._artifact(fd, name)
                        if (
                            current is None
                            or not os.path.samestat(expected, current)
                            or (current.st_size, current.st_mtime_ns)
                            != (expected.st_size, expected.st_mtime_ns)
                        ):
                            raise OSError(
                                "could not restore an output changed during publication"
                            )
                        if name in backups:
                            os.replace(
                                backups[name], name, src_dir_fd=fd, dst_dir_fd=fd
                            )
                        else:
                            self._unlink(fd, name)
                    except (OSError, ValueError) as error:
                        rollback_error = error
                if rollback_error is not None:
                    raise OSError(
                        f"dashboard publication rollback incomplete: {rollback_error}"
                    ) from publication_error
                raise

    def site_digests(self, site: Path) -> dict[str, str]:
        """Hash a freshly staged site, failing on unreadable or special entries."""
        entries = {}

        def visit(folder: Path) -> None:
            for item in folder.iterdir():
                mode = item.lstat().st_mode
                if stat.S_ISDIR(mode):
                    visit(item)
                elif stat.S_ISREG(mode):
                    entries[item.relative_to(site).as_posix()] = hashlib.sha256(
                        self.read_prospective(item, 1_000_000_000)
                    ).hexdigest()
                else:
                    raise ValueError("Unexpected site entry")

        if not stat.S_ISDIR(site.lstat().st_mode):
            raise ValueError("Unexpected site entry")
        visit(site)
        return entries
