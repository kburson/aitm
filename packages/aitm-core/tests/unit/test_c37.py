"""Verify the Linux sandbox profile and unavailable capability diagnostics."""

import sys
from pathlib import Path

import pytest

from aitm_core.verification import containment_linux
from aitm_core.verification.containment_linux import LinuxLane, linux_profile


def profile(
    inputs=("/fixture/source", "/fixture/runtime"),
    scratch="/fixture/output",
    tools=("/fixture/uv",),
):
    return linux_profile(
        tuple(map(Path, inputs)), Path(scratch), tuple(map(Path, tools))
    )


def test_profile_fences_network_and_process_authority():
    argv = profile()
    for flag in (
        "--unshare-user",
        "--unshare-net",
        "--unshare-ipc",
        "--unshare-pid",
        "--unshare-uts",
        "--disable-userns",
        "--new-session",
        "--die-with-parent",
    ):
        assert flag in argv
    assert ("--cap-drop", "ALL") in tuple(zip(argv, argv[1:]))
    assert "--share-net" not in argv


@pytest.mark.parametrize("path", ["/fixture/source", "/fixture/runtime", "/fixture/uv"])
def test_source_runtime_and_tools_are_read_only(path):
    argv = profile()
    assert ("--ro-bind", path, path) in tuple(zip(argv, argv[1:], argv[2:]))


def test_only_scratch_uses_a_writable_bind():
    argv = profile()
    assert [
        argv[index : index + 3] for index, term in enumerate(argv) if term == "--bind"
    ] == [("--bind", "/fixture/output", "/fixture/output")]
    assert argv[-2:] == ("--remount-ro", "/")


@pytest.mark.parametrize(
    "inputs,scratch,tools",
    [
        (("relative",), "/out", ("/tool/uv",)),
        (("/in",), "/", ("/tool/uv",)),
        (("/in",), "/in/out", ("/tool/uv",)),
        (("/in/out",), "/in", ("/tool/uv",)),
        (("/in",), "/out/../in", ("/tool/uv",)),
        (("/in",), "/out", ("relative-tool",)),
    ],
)
def test_profile_refuses_ambiguous_or_overlapping_mounts(inputs, scratch, tools):
    with pytest.raises(ValueError, match="Linux containment"):
        profile(inputs, scratch, tools)


def test_missing_helper_never_qualifies(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(containment_linux.os, "access", lambda *_: False)
    result = LinuxLane().probe()
    assert result.assurance is None
    assert "missing" in result.reason


def test_selected_helper_probes_through_bounded_process_port(tmp_path, monkeypatch):
    from aitm_core.verification.process import ProcessResult

    helper = tmp_path / "selected-bwrap"
    helper.touch(mode=0o700)
    monkeypatch.setattr(sys, "platform", "linux")
    actual = containment_linux.os.readlink

    def readlink(path, *args, **kwargs):
        if str(path).startswith("/proc/self/ns/"):
            return f"{Path(path).name}:[1]"
        return actual(path, *args, **kwargs)

    monkeypatch.setattr(containment_linux.os, "readlink", readlink)
    launches = []

    class Process:
        def __init__(self, *, timeout, stream_limit):
            assert timeout == 10
            assert stream_limit > 0

        def start(self, launch, stdout, stderr):
            launches.append(launch)
            proof = Path(launch.argv[-6])
            assert proof.parent == launch.cwd
            assert not stdout.is_relative_to(launch.cwd)
            assert not stderr.is_relative_to(launch.cwd)

            class Running:
                def finish(self):
                    proof.write_text("sandbox-active")
                    return ProcessResult(0)

            return Running()

    monkeypatch.setattr(containment_linux, "NativeVerificationProcess", Process)
    capability = containment_linux.LinuxLane(helper).probe()

    assert capability.assurance == "contained"
    assert len(launches) == 1
    assert launches[0].argv[0] == str(helper)
    assert launches[0].environment["HOME"] == str(launches[0].cwd)
