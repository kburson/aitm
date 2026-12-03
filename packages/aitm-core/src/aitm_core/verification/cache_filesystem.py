"""Filesystem operations for clone-local verification environments and receipts."""

import os
import shutil
import stat
from contextlib import AbstractContextManager, contextmanager
from hashlib import file_digest, sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Protocol

import rfc8785

from aitm_core.store.managed_files import MANAGED_FILES, ManagedFiles
from aitm_core.store.workspace_filesystem import NotRegularFile


class ProvisionUnavailable(ValueError):
    """The captured dependencies or environment could not be qualified."""


class CacheFilesystem(Protocol):
    def hash_file(self, path: Path) -> str: ...
    def lock(self, marker: Path) -> AbstractContextManager[None]: ...
    def read(self, path: Path) -> bytes: ...
    def read_receipt(self, path: Path) -> bytes: ...
    def publish_receipt(self, path: Path, content: bytes) -> None: ...
    def is_canonical(self, path: Path) -> bool: ...
    def is_directory(self, path: Path) -> bool: ...
    def receipt_exists(self, path: Path) -> bool: ...
    def stage_runtime(self, runtimes: Path) -> Path: ...
    def scratch(self, staged: Path) -> AbstractContextManager[Path]: ...
    def inventory(self, root: Path, python: str) -> str: ...
    def seal(self, root: Path) -> None: ...
    def installer_inventory(self, root: Path) -> str: ...
    def relocate_installer(self, root: Path, destination: Path) -> None: ...
    def copy_installer(self, root: Path, destination: Path) -> None: ...
    def discard(self, path: Path) -> None: ...


class PosixCacheFilesystem:
    def __init__(self, files: ManagedFiles = MANAGED_FILES):
        self._files = files

    def hash_file(self, path: Path) -> str:
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()

    def lock(self, marker: Path) -> AbstractContextManager[None]:
        return self._files.lock(marker.with_suffix(".lock"), private=True)

    def read(self, path: Path) -> bytes:
        current = self._files.snapshot(path)
        if current is None:
            raise FileNotFoundError(path)
        return current.content

    def read_receipt(self, path: Path) -> bytes:
        try:
            current = self._files.snapshot(path)
        except NotRegularFile:
            raise ProvisionUnavailable(
                "The verification receipt is not a private regular file."
            ) from None
        if current is None:
            raise FileNotFoundError(path)
        if current.links != 1:
            raise ProvisionUnavailable(
                "The verification receipt is not a private regular file."
            )
        return current.content

    def publish_receipt(self, path: Path, content: bytes) -> None:
        current = self._files.snapshot(path)
        if current is not None and current.links != 1:
            raise ProvisionUnavailable(
                "The verification receipt is not a private regular file."
            )
        self._files.publish(path, content, 0o600, observed=current, private=True)

    def is_canonical(self, path: Path) -> bool:
        return path.resolve(strict=True) == path

    def is_directory(self, path: Path) -> bool:
        return path.is_dir()

    def receipt_exists(self, path: Path) -> bool:
        return self._files.snapshot(path) is not None

    def stage_runtime(self, runtimes: Path) -> Path:
        return self._files.stage_directory(runtimes, "environment-")

    @contextmanager
    def scratch(self, staged: Path):
        with TemporaryDirectory(dir=staged) as temporary:
            yield Path(temporary)

    def copy_installer(self, root: Path, destination: Path) -> None:
        shutil.copytree(root, destination, symlinks=True)

    def discard(self, path: Path) -> None:
        try:
            if not stat.S_ISDIR(path.lstat().st_mode) or not self.is_canonical(path):
                raise ProvisionUnavailable("The cache scratch path changed.")
        except FileNotFoundError:
            return
        for directory, _, _ in os.walk(path):
            Path(directory).chmod(0o700)
        shutil.rmtree(path)

    @staticmethod
    def _walk(root: Path):
        def fail(error):
            raise error

        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ProvisionUnavailable(
                "The environment directory is not a real directory."
            )
        return os.walk(root, onerror=fail, followlinks=False)

    def inventory(self, root: Path, python: str) -> str:
        rows = []
        for directory, directories, files in self._walk(root):
            parent = Path(directory)
            for name in (*directories, *files):
                path = parent / name
                relative = path.relative_to(root).as_posix()
                state = path.lstat()
                mode = stat.S_IMODE(state.st_mode)
                if stat.S_ISLNK(state.st_mode):
                    target = path.resolve(strict=True)
                    link = os.readlink(path)
                    interpreter = (
                        PurePosixPath(relative).parent == PurePosixPath("bin")
                        and name.startswith("python")
                        and target == Path(python)
                    )
                    if not interpreter and (
                        Path(link).is_absolute() or not target.is_relative_to(root)
                    ):
                        raise ProvisionUnavailable(
                            "The installed inventory has an unqualified link."
                        )
                    rows.append((relative, "link", link))
                elif stat.S_ISDIR(state.st_mode) and not mode & 0o222:
                    rows.append((relative, "directory", mode))
                elif (
                    stat.S_ISREG(state.st_mode)
                    and state.st_nlink == 1
                    and not mode & 0o222
                ):
                    rows.append((relative, "file", mode, self.hash_file(path)))
                else:
                    raise ProvisionUnavailable(
                        "The installed inventory has mutable or unsupported entries."
                    )
        if (
            root.stat().st_mode & 0o222
            or not (root / "pyvenv.cfg").is_file()
            or not (root / "bin/python").is_file()
        ):
            raise ProvisionUnavailable(
                "The installed Python environment is incomplete."
            )
        return sha256(rfc8785.dumps(sorted(rows))).hexdigest()

    def seal(self, root: Path) -> None:
        for directory, directories, files in self._walk(root):
            parent = Path(directory)
            for name in (*directories, *files):
                path = parent / name
                state = path.lstat()
                if stat.S_ISREG(state.st_mode):
                    if state.st_nlink != 1:
                        raise ProvisionUnavailable(
                            "The installer produced a linked dependency file."
                        )
                    path.chmod(0o555 if state.st_mode & 0o111 else 0o444)
            parent.chmod(0o555)

    def installer_inventory(self, root: Path) -> str:
        rows = []
        for directory, directories, files in self._walk(root):
            parent = Path(directory)
            for name in (*directories, *files):
                path = parent / name
                relative = path.relative_to(root).as_posix()
                state = path.lstat()
                if stat.S_ISDIR(state.st_mode):
                    rows.append((relative, "directory", stat.S_IMODE(state.st_mode)))
                elif stat.S_ISREG(state.st_mode) and state.st_nlink == 1:
                    rows.append(
                        (
                            relative,
                            "file",
                            stat.S_IMODE(state.st_mode),
                            self.hash_file(path),
                        )
                    )
                elif stat.S_ISLNK(state.st_mode):
                    link = os.readlink(path)
                    if Path(link).is_absolute() or not path.resolve(
                        strict=True
                    ).is_relative_to(root):
                        raise ProvisionUnavailable(
                            "An installer cache link escapes its artifact."
                        )
                    rows.append((relative, "link", link))
                else:
                    raise ProvisionUnavailable(
                        "An installer cache entry cannot be copied safely."
                    )
        return sha256(rfc8785.dumps(sorted(rows))).hexdigest()

    def relocate_installer(self, root: Path, destination: Path) -> None:
        """Keep uv's internal wheel links valid when its cache is moved or copied."""
        for directory, directories, files in self._walk(root):
            parent = Path(directory)
            for name in (*directories, *files):
                path = parent / name
                if path.is_symlink():
                    target = path.resolve(strict=True)
                    if not target.is_relative_to(root):
                        raise ProvisionUnavailable(
                            "An installer cache link escapes its artifact."
                        )
                    relative = os.path.relpath(target, parent)
                    path.unlink()
                    path.symlink_to(relative)
        root.rename(destination)


CACHE_FILESYSTEM: CacheFilesystem = PosixCacheFilesystem()
