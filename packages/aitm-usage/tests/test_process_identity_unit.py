from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage import process_identity as process


@pytest.mark.parametrize("fault", ["namespace", "stat", "credentials"])
def test_linux_process_hop_refuses_unqualified_identity(monkeypatch, fault):
    fields = [b"S", b"4"] + [b"0"] * 17 + [b"120"]
    evidence = {
        "stat": b"19 (name with ) in it) " + b" ".join(fields),
        "status": b"Uid:\t100\t100\t100\t100\n",
    }
    if fault == "stat":
        evidence["stat"] = b"replaced process"
    elif fault == "credentials":
        evidence["status"] = b"Uid:\t200\t200\t200\t200\n"
    namespace = "foreign" if fault == "namespace" else "same"
    reader = Mock(side_effect=lambda fd, name: evidence[name])
    monkeypatch.setattr(process, "_read_proc", reader)
    monkeypatch.setattr(process, "_linux_context", lambda: ("same", "same"))
    monkeypatch.setattr(
        process,
        "os",
        SimpleNamespace(readlink=lambda *_, **__: namespace, geteuid=lambda: 100),
    )
    assert process._linux_hop(8, 19) is None
    if fault == "namespace":
        reader.assert_not_called()


def test_linux_process_clock_requires_observed_boot_time(monkeypatch):
    stat_entry = SimpleNamespace(open=Mock(return_value=BytesIO(b"cpu 0 0 0 0\n")))

    class Proc:
        def __truediv__(self, name):
            assert name == "stat"
            return stat_entry

    monkeypatch.setattr(process, "_PROC", Proc())
    monkeypatch.setattr(process, "os", SimpleNamespace(sysconf=lambda _: 100))
    with pytest.raises(ValueError, match="boot time unavailable"):
        process._linux_started(1000)
    stat_entry.open.assert_called_once_with("rb")


@pytest.mark.parametrize("fault", ["relative-image", "different-inode"])
def test_linux_executable_rejects_unsafe_path_or_a_disagreeing_descriptor(
    monkeypatch, fault
):
    image = Mock(spec=Path)
    image.is_absolute.return_value = fault != "relative-image"
    image.resolve.return_value = image
    image.stat.return_value = object()
    identity = object()
    monkeypatch.setattr(process, "Path", lambda _: image)
    monkeypatch.setattr(
        process,
        "os",
        SimpleNamespace(
            readlink=lambda *_a, **_kw: "fixture",
            stat=lambda *_a, **_kw: identity,
            path=SimpleNamespace(samestat=lambda first, second: first is second),
        ),
    )
    assert process._linux_executable(8) is None
    if fault == "relative-image":
        image.resolve.assert_not_called()


@pytest.mark.parametrize(
    "changed", ["foreign-proc", "missing-first", "changed-image", "changed-process"]
)
def test_linux_observation_holds_when_either_process_pin_changes(monkeypatch, changed):
    read_hop = Mock(
        side_effect=[None, (4, 6)] if changed == "missing-first" else [(4, 5), (4, 6)]
    )
    pinned_image = (Path("/runner"), (1, 2, 3, 4))
    read_image = Mock(
        side_effect=[pinned_image, None if changed == "changed-image" else pinned_image]
    )
    opened, closed = Mock(return_value=8), Mock()
    monkeypatch.setattr(process, "_linux_hop", read_hop)
    monkeypatch.setattr(process, "_linux_executable", read_image)
    monkeypatch.setattr(
        process, "_linux_started", lambda ticks: datetime(2026, 12, 6, tzinfo=UTC)
    )
    monkeypatch.setattr(
        process,
        "os",
        SimpleNamespace(
            readlink=lambda _: "other" if changed == "foreign-proc" else "7",
            getpid=lambda: 7,
            open=opened,
            close=closed,
            O_RDONLY=process.os.O_RDONLY,
            O_DIRECTORY=process.os.O_DIRECTORY,
            O_NOFOLLOW=process.os.O_NOFOLLOW,
        ),
    )
    assert process._linux_observation(19, include_image=True) is None
    if changed == "foreign-proc":
        opened.assert_not_called()
        closed.assert_not_called()
    else:
        closed.assert_called_once_with(8)


def test_darwin_executable_refuses_nonregular_image(monkeypatch):
    image = Mock(spec=Path)
    image.is_absolute.return_value = True
    image.resolve.return_value = image
    image.stat.return_value = SimpleNamespace(st_mode=process.stat.S_IFDIR)

    def image_path(pid, buffer, size):
        buffer.value = b"/fixture/image"
        return len(buffer.value)

    monkeypatch.setattr(process, "Path", lambda value: image)
    monkeypatch.setattr(
        process, "_libproc", lambda: SimpleNamespace(proc_pidpath=image_path)
    )
    assert process._darwin_executable(8) is None
    image.stat.assert_called_once_with(follow_symlinks=False)


def test_process_observer_refuses_invalid_ids_and_unavailable_observations(monkeypatch):
    source = Mock(side_effect=OSError("process exited"))
    monkeypatch.setattr(process, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(process, "_linux_observation", source)
    native = process.NativeProcessObserver()
    assert native.identity(False) is None
    source.assert_not_called()
    assert native.hop(42) is None
    source.assert_called_once_with(42, include_image=False)
    source.side_effect = None
    source.return_value = None
    assert native.hop(42) is None
    assert native.identity(42) is None
