"""Host filesystem operations for private state and writer guards."""

import ctypes
import errno
import os
import secrets
import stat
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO

_ACL_TYPE_EXTENDED = 0x100
_ACL_EMPTY = b"!#acl 1\n"
# The default macOS home ancestry carries this non-inheriting delete protection.
_ACL_DENY_DELETE = (
    _ACL_EMPTY + b"group:ABCDEFAB-CDEF-ABCD-EFAB-CDEF0000000C:everyone:12:deny:delete\n"
)


class HostFilesystemError(RuntimeError):
    """The host could not safely access or publish private filesystem state."""


@cache
def _mac_acl() -> ctypes.CDLL:
    try:
        lib = ctypes.CDLL(None, use_errno=True)
        lib.acl_get_link_np.argtypes = [ctypes.c_char_p, ctypes.c_int]
        lib.acl_get_link_np.restype = ctypes.c_void_p
        lib.acl_get_fd_np.argtypes = [ctypes.c_int, ctypes.c_int]
        lib.acl_get_fd_np.restype = ctypes.c_void_p
        lib.acl_to_text.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ssize_t)]
        lib.acl_to_text.restype = ctypes.c_void_p
        lib.acl_free.argtypes = [ctypes.c_void_p]
        lib.acl_free.restype = ctypes.c_int
    except (AttributeError, OSError):
        raise HostFilesystemError("Private ACL validation is unavailable") from None
    return lib


def _check_mac_acl(target: Path | int, *, ancestor: bool) -> None:
    lib = _mac_acl()
    ctypes.set_errno(0)
    if isinstance(target, Path):
        acl = lib.acl_get_link_np(os.fsencode(target), _ACL_TYPE_EXTENDED)
    else:
        acl = lib.acl_get_fd_np(target, _ACL_TYPE_EXTENDED)
    if not acl:
        if ctypes.get_errno() == errno.ENOENT:
            return
        raise HostFilesystemError("Unable to validate private ACL")
    try:
        text = lib.acl_to_text(acl, None)
        if not text:
            raise HostFilesystemError("Unable to classify private ACL")
        try:
            value = ctypes.string_at(text)
        finally:
            lib.acl_free(text)
    finally:
        lib.acl_free(acl)
    if value != _ACL_EMPTY and not (ancestor and value == _ACL_DENY_DELETE):
        raise HostFilesystemError("Unsafe private ACL")


def _check_linux_acl(target: Path | int) -> None:
    getxattr = getattr(os, "getxattr", None)
    if getxattr is None:
        raise HostFilesystemError("Private ACL validation is unavailable")
    is_path = isinstance(target, Path)
    try:
        info = target.lstat() if is_path else os.fstat(target)
    except OSError:
        raise HostFilesystemError("Unable to validate private ACL") from None
    attributes = ("system.posix_acl_access",)
    # Only directories can carry a default ACL for newly created descendants.
    if stat.S_ISDIR(info.st_mode):
        attributes += ("system.posix_acl_default",)
    for attribute in attributes:
        try:
            getxattr(target, attribute, follow_symlinks=not is_path)
        except OSError as exc:
            if exc.errno != errno.ENODATA:
                raise HostFilesystemError("Unable to validate private ACL") from None
        else:
            raise HostFilesystemError("Unsafe private ACL")


def _leaf_name(name: str) -> str:
    if name in ("", ".", "..") or "/" in name or "\0" in name:
        raise ValueError("Private filesystem requires a canonical entry name")
    return name


def _private_file_mode(mode: int) -> int:
    if mode not in (0o600, 0o700):
        raise ValueError("Private filesystem requires an owner-only file mode")
    return mode


class PrivateFilesystem:
    """Native ACL and descriptor operations for authorized private paths."""

    def __init__(self, *, platform: str | None = None) -> None:
        self._platform = platform

    @staticmethod
    def effective_uid() -> int:
        effective_uid = getattr(os, "geteuid", None)
        if effective_uid is None:
            raise HostFilesystemError("Private filesystem is unavailable")
        return effective_uid()

    def _host(self) -> str:
        return sys.platform if self._platform is None else self._platform

    def check_acl(self, target: Path | int, *, ancestor: bool = False) -> None:
        host = self._host()
        if host == "darwin":
            _check_mac_acl(target, ancestor=ancestor)
        elif host == "linux":
            _check_linux_acl(target)
        else:
            raise HostFilesystemError("Private ACL validation is unavailable")

    def account_control_root(self, uid: int) -> Path:
        """Resolve the per-account writer guard independently of the environment."""
        host = self._host()
        if host == "darwin":
            suffix = Path("Library", "Application Support")
        elif host == "linux":
            suffix = Path(".local", "state")
        else:
            raise HostFilesystemError(
                "Unable to resolve private account control location"
            )
        import pwd

        try:
            home = Path(pwd.getpwuid(uid).pw_dir)
        except (KeyError, OSError):
            raise HostFilesystemError(
                "Unable to resolve private account control location"
            ) from None
        if not home.is_absolute():
            raise HostFilesystemError(
                "Unable to resolve private account control location"
            )
        return home / suffix / "aitm-usage-control"

    @staticmethod
    def path_info(path: Path) -> os.stat_result:
        return path.lstat()

    @staticmethod
    def descriptor_info(fd: int) -> os.stat_result:
        return os.fstat(fd)

    def open_directory(self, path: Path) -> int:
        if self._host() not in ("darwin", "linux"):
            raise HostFilesystemError("Private filesystem is unavailable")
        return os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)

    @contextmanager
    def _parent(self, path: Path) -> Iterator[int]:
        """Pin the authorized parent while opening its single named entry."""
        if path.name in ("", ".", "..") or ".." in path.parts:
            raise HostFilesystemError("Private filesystem requires a canonical entry")
        parent = self.open_directory(path.parent)
        try:
            yield parent
        finally:
            self.close(parent)

    @staticmethod
    def open_read_path(path: Path) -> int:
        """Open a caller-validated pathname without following its leaf."""
        return os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)

    def open_read(self, path: Path) -> int:
        with self._parent(path) as parent:
            return self.open_read_at(parent, path.name)

    @staticmethod
    def open_read_at(directory: int, name: str) -> int:
        return os.open(
            _leaf_name(name),
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=directory,
        )

    def open_lease(self, path: Path, *, create: bool) -> tuple[int, bool]:
        flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
        with self._parent(path) as parent:
            if create:
                try:
                    return os.open(
                        path.name, flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=parent
                    ), True
                except FileExistsError:
                    pass
            return os.open(path.name, flags, dir_fd=parent), False

    def create_file(self, path: Path) -> int:
        with self._parent(path) as parent:
            return self.create_file_at(parent, path.name)

    @staticmethod
    def create_file_at(directory: int, name: str, *, mode: int = 0o600) -> int:
        return os.open(
            _leaf_name(name),
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            _private_file_mode(mode),
            dir_fd=directory,
        )

    @staticmethod
    def create_readonly_executable_at(directory: int, name: str) -> int:
        """Exclusively create an owner-only executable for a pinned staging write."""
        return os.open(
            _leaf_name(name),
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o500,
            dir_fd=directory,
        )

    @staticmethod
    def entry_info(directory: int, name: str) -> os.stat_result:
        return os.stat(_leaf_name(name), dir_fd=directory, follow_symlinks=False)

    @staticmethod
    def entry_link_at(directory: int, name: str) -> str:
        return os.readlink(_leaf_name(name), dir_fd=directory)

    @staticmethod
    def is_executable(path: Path) -> bool:
        return os.access(path, os.X_OK)

    @staticmethod
    def make_directory_at(directory: int, name: str) -> None:
        os.mkdir(_leaf_name(name), 0o700, dir_fd=directory)

    @staticmethod
    def replace_entry_at(directory: int, source: str, destination: str) -> None:
        os.replace(
            _leaf_name(source),
            _leaf_name(destination),
            src_dir_fd=directory,
            dst_dir_fd=directory,
        )

    @staticmethod
    def unlink_entry_at(directory: int, name: str) -> None:
        os.unlink(_leaf_name(name), dir_fd=directory)

    @staticmethod
    def remove_directory_at(directory: int, name: str) -> None:
        """Remove only an empty leaf directory from a pinned parent."""
        os.rmdir(_leaf_name(name), dir_fd=directory)

    def remove_tree_at(self, parent: int, name: str, selected: int) -> None:
        """Retire the selected directory without following links during traversal."""
        identity = self.descriptor_info(selected)
        if not stat.S_ISDIR(identity.st_mode):
            raise HostFilesystemError("Safe private tree removal is unavailable")
        if not os.path.samestat(identity, self.entry_info(parent, name)):
            raise HostFilesystemError("Selected private directory changed")
        with self._retiring_directory(parent, name, selected) as custody:
            self._require_staging_entry(custody, "entry", identity)
            try:
                self._clear_staging_contents(selected)
                self._require_staging_entry(custody, "entry", identity)
                self.remove_directory_at(custody, "entry")
            except (OSError, HostFilesystemError):
                try:
                    self._require_staging_entry(custody, "entry", identity)
                except (FileNotFoundError, HostFilesystemError):
                    pass
                else:
                    if not self.publish_noreplace(custody, "entry", parent, name):
                        raise HostFilesystemError(
                            "Partially removed private directory retained in quarantine"
                        ) from None
                raise

    @staticmethod
    def list_entries(directory: int) -> tuple[str, ...]:
        return tuple(os.listdir(directory))

    @staticmethod
    @contextmanager
    def publication_lock(directory: int) -> Iterator[None]:
        """Hold the blocking publication mutex on an already pinned directory."""
        try:
            import fcntl
        except ImportError:
            raise HostFilesystemError(
                "Private filesystem locking is unavailable"
            ) from None
        fcntl.flock(directory, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(directory, fcntl.LOCK_UN)

    @staticmethod
    def lock_lease(fd: int) -> None:
        try:
            import fcntl
        except ImportError:
            raise HostFilesystemError(
                "Private filesystem locking is unavailable"
            ) from None
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @staticmethod
    def reader(fd: int) -> BinaryIO:
        return os.fdopen(fd, "rb")

    @staticmethod
    def writer(fd: int) -> BinaryIO:
        return os.fdopen(fd, "wb")

    @staticmethod
    def enforce_file_mode(fd: int, *, mode: int = 0o600) -> None:
        os.fchmod(fd, _private_file_mode(mode))

    @staticmethod
    def close(fd: int) -> None:
        os.close(fd)

    @staticmethod
    def sync(fd: int) -> None:
        os.fsync(fd)

    def sync_directory(self, path: Path) -> None:
        fd = self.open_directory(path)
        try:
            self.sync(fd)
        finally:
            self.close(fd)

    @staticmethod
    def make_directory(path: Path) -> None:
        path.mkdir(mode=0o700)

    @staticmethod
    def staging_directory(
        root: Path, *, prefix: str = ".initializing-", delete: bool = True
    ) -> TemporaryDirectory[str]:
        return TemporaryDirectory(prefix=prefix, dir=root, delete=delete)

    @staticmethod
    def _open_directory_at(parent: int, name: str) -> int:
        return os.open(
            _leaf_name(name),
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
            dir_fd=parent,
        )

    @contextmanager
    def staging_directory_at(
        self, parent: int, *, prefix: str
    ) -> Iterator[tuple[str, os.stat_result]]:
        """Create and clean up a private scratch directory under a pinned parent."""
        name = prefix + secrets.token_hex(16)
        self.make_directory_at(parent, name)
        identity = self.entry_info(parent, name)
        staging = self._open_directory_at(parent, name)
        try:
            if not os.path.samestat(identity, self.descriptor_info(staging)):
                raise HostFilesystemError("Private staging directory changed")
            try:
                yield name, identity
            finally:
                self._retire_staging_directory(parent, name, staging)
        finally:
            self.close(staging)

    def _retire_staging_directory(self, parent: int, name: str, staging: int) -> None:
        with self._retiring_directory(parent, name, staging) as custody:
            self._clear_staging_contents(staging)
            self._require_staging_entry(custody, "entry", self.descriptor_info(staging))
            self.remove_directory_at(custody, "entry")

    @contextmanager
    def _retiring_directory(
        self, parent: int, name: str, selected: int
    ) -> Iterator[int]:
        """Check custody after detaching the entry into a private namespace."""
        quarantine = ".retiring-" + secrets.token_hex(16)
        self.make_directory_at(parent, quarantine)
        identity = self.entry_info(parent, quarantine)
        custody = self._open_directory_at(parent, quarantine)
        owned = False
        try:
            observed = self.descriptor_info(custody)
            if (
                not os.path.samestat(identity, observed)
                or observed.st_uid != self.effective_uid()
                or stat.S_IMODE(observed.st_mode) != 0o700
            ):
                raise HostFilesystemError("Private staging quarantine changed")
            self.check_acl(custody)
            owned = True
            if not self.publish_noreplace(parent, name, custody, "entry"):
                raise HostFilesystemError("Private staging quarantine is occupied")
            if not os.path.samestat(
                self.descriptor_info(selected), self.entry_info(custody, "entry")
            ):
                if not self.publish_noreplace(custody, "entry", parent, name):
                    raise HostFilesystemError(
                        "Changed staging entry retained in quarantine"
                    )
                raise HostFilesystemError("Private staging directory changed")
            yield custody
        finally:
            # A retained entry is never removed as part of retiring the wrapper.
            try:
                if (
                    owned
                    and not self.list_entries(custody)
                    and os.path.samestat(identity, self.entry_info(parent, quarantine))
                ):
                    self.remove_directory_at(parent, quarantine)
            finally:
                self.close(custody)

    def _require_staging_entry(
        self, directory: int, name: str, identity: os.stat_result
    ) -> None:
        if not os.path.samestat(identity, self.entry_info(directory, name)):
            raise HostFilesystemError("Private staging directory changed")

    def _clear_staging_contents(self, directory: int) -> None:
        """Remove contents through the held directory, never through its path."""
        entries = [
            (name, self.entry_info(directory, name))
            for name in self.list_entries(directory)
        ]
        for name, identity in entries:
            if stat.S_ISDIR(identity.st_mode):
                child = self._open_directory_at(directory, name)
                try:
                    if not os.path.samestat(identity, self.descriptor_info(child)):
                        raise HostFilesystemError("Private staging directory changed")
                    self._clear_staging_contents(child)
                    self._require_staging_entry(directory, name, identity)
                    self.remove_directory_at(directory, name)
                finally:
                    self.close(child)
            else:
                self._require_staging_entry(directory, name, identity)
                self.unlink_entry_at(directory, name)

    @staticmethod
    def publish_directory(staging: Path, destination: Path) -> None:
        staging.rename(destination)

    def _rename_entries(
        self, src_dir: int, src: str, dst_dir: int, dst: str, *, exchange: bool
    ) -> bool:
        for name in (src, dst):
            if name in ("", ".", "..") or "/" in name or "\0" in name:
                raise HostFilesystemError(
                    "Atomic filesystem rename requires entry names"
                )
        if self._host() == "darwin":
            rename = _native_rename("renameatx_np")
            flags = 0x2 if exchange else 0x4  # RENAME_SWAP / RENAME_EXCL
        elif self._host() == "linux":
            rename = _native_rename("renameat2")
            flags = 0x2 if exchange else 0x1  # RENAME_EXCHANGE / RENAME_NOREPLACE
        else:
            raise HostFilesystemError("Atomic filesystem rename is unavailable")
        source, destination = os.fsencode(src), os.fsencode(dst)
        ctypes.set_errno(0)
        if rename(src_dir, source, dst_dir, destination, flags) == 0:
            return True
        if not exchange and ctypes.get_errno() == errno.EEXIST:
            return False
        raise HostFilesystemError("Unable to rename private entries atomically")

    def publish_noreplace(self, src_dir: int, src: str, dst_dir: int, dst: str) -> bool:
        """Move an exact directory entry and retain an existing destination."""
        return self._rename_entries(src_dir, src, dst_dir, dst, exchange=False)

    def exchange_entries(self, src_dir: int, src: str, dst_dir: int, dst: str) -> None:
        """Swap exact entries. The caller owns the surrounding durability policy."""
        self._rename_entries(src_dir, src, dst_dir, dst, exchange=True)

    @staticmethod
    def directory_entry_identity(parent: int, name: str) -> tuple[int, int]:
        info = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISDIR(info.st_mode):
            raise HostFilesystemError("Expected a private directory entry")
        return info.st_dev, info.st_ino


private_filesystem = PrivateFilesystem()


def check_private_acl(target: Path | int, *, ancestor: bool = False) -> None:
    """Check the ACL on a path without following its leaf, or on an open descriptor."""
    private_filesystem.check_acl(target, ancestor=ancestor)


def account_control_root(uid: int) -> Path:
    """Resolve the per-account writer guard independently of the environment."""
    return private_filesystem.account_control_root(uid)


@cache
def _native_rename(symbol: str):
    try:
        rename = getattr(ctypes.CDLL(None, use_errno=True), symbol)
    except (AttributeError, OSError):
        raise HostFilesystemError("Atomic filesystem rename is unavailable") from None
    rename.argtypes = [
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    ]
    rename.restype = ctypes.c_int
    return rename


def publish_noreplace(src_dir: int, src: str, dst_dir: int, dst: str) -> bool:
    """Move an entry atomically, returning False only for an existing destination."""
    return private_filesystem.publish_noreplace(src_dir, src, dst_dir, dst)


def exchange_entries(src_dir: int, src: str, dst_dir: int, dst: str) -> None:
    """Swap two entries atomically or raise. Callers sync the affected parents."""
    private_filesystem.exchange_entries(src_dir, src, dst_dir, dst)
