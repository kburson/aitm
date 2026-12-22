"""Exercise dashboard publication decisions with injected filesystem operations."""

import io
import os
import stat
from collections import ChainMap
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.story_dashboard import filesystem


def inode(number, *, mode=stat.S_IFREG, size=3):
    return SimpleNamespace(
        st_dev=1, st_ino=number, st_mode=mode, st_size=size, st_mtime_ns=1
    )


@pytest.mark.parametrize(
    "has_prior, interfered",
    [(True, False), (False, False), (True, True)],
    ids=["restore-prior", "remove-new", "refuse-foreign-replacement"],
)
def test_publication_failure_recovers_only_the_first_owned_artifact(
    monkeypatch, has_prior, interfered
):
    fs = filesystem.DashboardFilesystem()
    initial = {"first": inode(1)} if has_prior else {}
    files = initial.copy()
    directory_info = inode(2, mode=stat.S_IFDIR)
    failure = OSError("replace failed for second artifact")
    foreign = inode(12)

    def stage(fd, data):
        temp = f"tmp-{data.decode()}"
        files[temp] = inode(len(files) + 20, size=len(data))
        return temp

    def replace(source, destination, **_):
        if destination == "second":
            if interfered:
                files["first"] = foreign
            raise failure
        files[destination] = files.pop(source)

    def status(name, **_):
        if name not in files:
            raise FileNotFoundError(name)
        return files[name]

    def unlink(name, **_):
        if name not in files:
            raise FileNotFoundError(name)
        del files[name]

    def link(source, destination, **_):
        files[destination] = files[source]

    ports = SimpleNamespace(
        **ChainMap(
            {
                "open": Mock(return_value=3),
                "close": Mock(),
                "fstat": lambda _: directory_info,
                "stat": status,
                "listdir": lambda _: list(files),
                "replace": replace,
                "unlink": unlink,
                "link": link,
            },
            vars(os),
        )
    )
    monkeypatch.setattr(filesystem, "os", ports)
    monkeypatch.setattr(fs, "_stage", stage)
    monkeypatch.setattr(fs, "_temporary_name", lambda: "backup-first")
    monkeypatch.setattr(Path, "stat", lambda *_args, **_kwargs: directory_info)

    with pytest.raises(OSError) as caught:
        fs.publish(
            Path("/fixture/output"),
            {"first": b"new", "second": b"data"},
            lambda path: path,
            create_directory=False,
        )

    if interfered:
        assert "rollback incomplete" in str(caught.value)
        assert caught.value.__cause__ is failure
        assert files == {"first": foreign}
    else:
        assert caught.value is failure
        assert files == initial
    ports.close.assert_called_once_with(3)


def test_stage_failure_discards_unpublished_bytes(monkeypatch):
    fs = filesystem.DashboardFilesystem()

    class BadFile(io.BytesIO):
        def flush(self):
            raise OSError("staged bytes could not be flushed")

    ports = SimpleNamespace(
        **ChainMap(
            {
                "open": Mock(return_value=4),
                "fdopen": Mock(return_value=BadFile()),
                "unlink": Mock(),
            },
            vars(os),
        )
    )
    monkeypatch.setattr(filesystem, "os", ports)
    monkeypatch.setattr(fs, "_temporary_name", lambda: ".staged")

    with pytest.raises(OSError, match="could not be flushed"):
        fs._stage(5, b"untouched")

    ports.unlink.assert_called_once_with(".staged", dir_fd=5)


def test_publication_refuses_directory_identity_drift(monkeypatch):
    fs = filesystem.DashboardFilesystem()
    ports = SimpleNamespace(
        **ChainMap({"fstat": lambda _: inode(1, mode=stat.S_IFDIR)}, vars(os))
    )
    monkeypatch.setattr(filesystem, "os", ports)
    monkeypatch.setattr(
        Path, "stat", lambda *_args, **_kwargs: inode(2, mode=stat.S_IFDIR)
    )

    with pytest.raises(ValueError, match="directory changed"):
        fs._check_directory(5, Path("/fixture/output"), lambda item: item)


def test_prospective_receipt_refuses_bytes_beyond_its_bound(monkeypatch):
    fs = filesystem.DashboardFilesystem()
    content = io.BytesIO(b"0123456789")
    ports = SimpleNamespace(
        **ChainMap(
            {
                "open": Mock(return_value=4),
                "fdopen": Mock(return_value=content),
                "fileno": Mock(),
                "fstat": lambda _: inode(1, size=10),
            },
            vars(os),
        )
    )
    monkeypatch.setattr(filesystem, "os", ports)
    monkeypatch.setattr(content, "fileno", lambda: 4)

    with pytest.raises(ValueError, match="bounded regular local file"):
        fs.read_prospective(Path("/fixture/receipt.json"), 9)

    assert content.closed


def test_render_paths_reject_symlink_and_same_file_before_publication():
    source, destination, target = Mock(), Mock(), Mock()
    source.expanduser.return_value.resolve.return_value = Path("/fixture/source.json")
    destination.expanduser.return_value.is_symlink.side_effect = [True, False, False]
    target.exists.return_value = True
    target.samefile.side_effect = [True, False]
    authorize = Mock(return_value=target)
    fs = filesystem.DashboardFilesystem()

    with pytest.raises(ValueError, match="exact regular file"):
        fs.render_paths(source, destination, authorize)
    authorize.assert_not_called()
    with pytest.raises(ValueError, match="cannot replace"):
        fs.render_paths(source, destination, authorize)
    assert fs.render_paths(source, destination, authorize)[1] is target


def test_publication_rejects_path_escape_and_authority_drift_before_opening():
    fs = filesystem.DashboardFilesystem()
    destination = Path("/fixture/output")
    with pytest.raises(ValueError, match="single filename"):
        fs.publish(destination, {"../foreign.json": b""}, lambda value: value)
    foreign = destination.parent / "elsewhere.json"
    with pytest.raises(ValueError, match="exact regular files"):
        fs.publish(
            destination,
            {"snapshot.json": b""},
            lambda value: destination if value == destination else foreign,
        )


def test_existing_artifact_requires_regular_directory_entry(monkeypatch):
    fs = filesystem.DashboardFilesystem()
    for mode, listing in ((stat.S_IFDIR, ["snapshot.json"]), (stat.S_IFREG, [])):
        ports = SimpleNamespace(
            **ChainMap(
                {
                    "stat": lambda *_, **_kw: inode(3, mode=mode),
                    "listdir": lambda _: listing,
                },
                vars(os),
            )
        )
        monkeypatch.setattr(filesystem, "os", ports)
        with pytest.raises(ValueError, match="exact regular files"):
            fs._artifact(3, "snapshot.json")


def test_site_inventory_recurse_and_reject_nonregular(monkeypatch):
    fs = filesystem.DashboardFilesystem()
    root = Path("site")
    folder = root / "viewer"
    page = folder / "index.html"
    modes = {root: stat.S_IFDIR, folder: stat.S_IFDIR, page: stat.S_IFREG}
    tree = {root: [folder], folder: [page]}
    monkeypatch.setattr(Path, "iterdir", lambda path: iter(tree[path]))
    monkeypatch.setattr(Path, "lstat", lambda path: inode(1, mode=modes[path]))
    read = Mock(return_value=b"abc")
    monkeypatch.setattr(fs, "read_prospective", read)
    assert fs.site_digests(root) == {
        "viewer/index.html": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    }
    read.assert_called_once_with(page, 1_000_000_000)
    read.reset_mock()
    for path, mode in (
        (page, stat.S_IFIFO),
        (folder, stat.S_IFLNK),
        (root, stat.S_IFLNK),
    ):
        previous, modes[path] = modes[path], mode
        with pytest.raises(ValueError, match="Unexpected site entry"):
            fs.site_digests(root)
        modes[path] = previous
    read.assert_not_called()
