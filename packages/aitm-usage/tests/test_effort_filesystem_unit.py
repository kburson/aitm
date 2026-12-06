from io import BytesIO
from pathlib import PureWindowsPath
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage.effort import filesystem


class MemoryFile(BytesIO):
    def fileno(self):
        return 27


class WindowsPath:
    """A typed path backed by an injected observation and byte source."""

    def __init__(self, path, volume):
        self.path = PureWindowsPath(path)
        self.volume = volume

    def __truediv__(self, name):
        return WindowsPath(self.path / name, self.volume)

    @property
    def anchor(self):
        return self.path.anchor

    @property
    def drive(self):
        return self.path.drive

    @property
    def parts(self):
        return self.path.parts

    def absolute(self):
        return self

    def is_absolute(self):
        return self.path.is_absolute()

    def lstat(self):
        return self.volume.observe(str(self.path))

    def open(self, mode):
        return self.volume.open(str(self.path), mode)


def file_info(*, inode, mode, stamp=100, attributes=0):
    return SimpleNamespace(
        st_dev=1,
        st_ino=inode,
        st_mode=mode,
        st_size=8,
        st_mtime_ns=stamp,
        st_file_attributes=attributes,
    )


@pytest.fixture
def effort_volume(monkeypatch):
    directory = file_info(inode=1, mode=filesystem.stat.S_IFDIR)
    file = file_info(inode=2, mode=filesystem.stat.S_IFREG)
    states = {"C:\\": directory, "C:\\Report": file}
    volume = SimpleNamespace(
        states=states,
        observe=Mock(side_effect=states.__getitem__),
        listdir=Mock(return_value=["Report"]),
        open=Mock(side_effect=lambda name, mode: MemoryFile(b"receipt!")),
        fstat=Mock(return_value=file),
    )
    monkeypatch.setattr(filesystem, "Path", lambda name: WindowsPath(name, volume))
    monkeypatch.setattr(
        filesystem, "os", SimpleNamespace(listdir=volume.listdir, fstat=volume.fstat)
    )
    return volume


@pytest.mark.parametrize(
    "path,message",
    [
        ("C:Report", "canonical"),
        ("C:\\..\\Report", "canonical"),
        ("C:\\Report:alternate", "canonical"),
        ("\\\\server\\share\\Report", "local Windows"),
    ],
)
def test_windows_input_rejects_paths_outside_the_canonical_volume_contract(
    effort_volume, path, message
):
    with pytest.raises(OSError, match=message):
        filesystem.WindowsEffortFilesystem().read_bounded(
            WindowsPath(path, effort_volume), 3
        )
    effort_volume.observe.assert_not_called()
    effort_volume.open.assert_not_called()


@pytest.mark.parametrize("observation", ["directory-alias", "file-reparse"])
def test_windows_input_rejects_aliases_and_reparse_points(effort_volume, observation):
    if observation == "directory-alias":
        effort_volume.listdir.return_value = ["report"]
        expected = "exact Windows effort input path"
    else:
        effort_volume.states["C:\\Report"] = file_info(
            inode=2,
            mode=filesystem.stat.S_IFREG,
            attributes=filesystem.stat.FILE_ATTRIBUTE_REPARSE_POINT,
        )
        expected = "regular Windows effort input file"
    with pytest.raises(OSError, match=expected):
        filesystem.WindowsEffortFilesystem().read_bounded(
            WindowsPath("C:\\Report", effort_volume), 3
        )
    effort_volume.open.assert_not_called()


@pytest.mark.parametrize(
    "stage", ["before read", "during read", "path rebound", "stable"]
)
def test_windows_input_binds_file_identity_across_a_bounded_read(effort_volume, stage):
    original = effort_volume.states["C:\\Report"]
    changed = file_info(inode=7, mode=filesystem.stat.S_IFREG)
    if stage == "before read":
        effort_volume.fstat.return_value = changed
    elif stage == "during read":
        effort_volume.fstat.side_effect = [original, changed]
    elif stage == "path rebound":
        effort_volume.observe.side_effect = [
            effort_volume.states["C:\\"],
            original,
            effort_volume.states["C:\\"],
            changed,
        ]
    path = WindowsPath("C:\\Report", effort_volume)
    reader = filesystem.WindowsEffortFilesystem()
    if stage == "stable":
        assert reader.read_bounded(path, 3) == b"rec"
    else:
        match = (
            "path changed during read"
            if stage == "path rebound"
            else f"changed {stage}"
        )
        with pytest.raises(OSError, match=match):
            reader.read_bounded(path, 3)
    effort_volume.open.assert_called_once_with("C:\\Report", "rb")


def test_windows_platform_selects_exact_path_reader(monkeypatch):
    monkeypatch.setattr(filesystem, "sys", SimpleNamespace(platform="win32"))
    assert isinstance(
        filesystem.select_effort_filesystem(), filesystem.WindowsEffortFilesystem
    )
