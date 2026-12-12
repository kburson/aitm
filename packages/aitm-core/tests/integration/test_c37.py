"""Qualify the real Bubblewrap adapter with synthetic source and runtime inputs."""

import os
import shlex
import socket
import subprocess
import sys
from pathlib import Path
from shutil import which

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.verification import CapturedInputs, CaptureManifest
from aitm_core.verification.containment_linux import BUBBLEWRAP, NAMESPACES, LinuxLane
from aitm_core.verification.lanes import LaunchResources
from aitm_core.verification.process import NativeVerificationProcess, ProcessResult
from aitm_core.verification.provision import (
    EnvironmentIdentity,
    EnvironmentReceipt,
    PreparedEnvironment,
    ProvisionTools,
)

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/linux_containment_probe.py"


def require_bubblewrap(lane):
    capability = lane.probe()
    if capability.assurance == "contained":
        return
    if os.getenv("AITM_REQUIRE_LINUX_CONTAINMENT"):
        pytest.fail(capability.reason)
    pytest.skip(capability.reason)


def resources(tmp_path):
    source = tmp_path / "capture" / "source"
    source.mkdir(parents=True)
    (source / "probe.py").write_bytes(FIXTURE.read_bytes())
    (source / "pyproject.toml").write_text(
        '[project]\nname = "contained-fixture"\nversion = "0.0.1"\n'
    )
    runtime = tmp_path / "runtime"
    # A nested test venv can refer to the outer launcher, which is outside
    # the read-only runtime and selected Python roots mounted by Bubblewrap.
    python = Path(sys.executable).resolve(strict=True)
    subprocess.run(
        (python, "-m", "venv", "--without-pip", runtime),
        check=True,
        capture_output=True,
    )
    assert (runtime / "bin/python3").resolve(strict=True) == python
    (runtime / "runtime.txt").write_bytes(b"prepared runtime")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    revision = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    stamp = "c" * 64
    capture = CapturedInputs(
        source.parent,
        CaptureManifest(
            authority_store="fixture",
            story=37,
            attempt="fixture",
            binding="fixture",
            generation=1,
            branch="refs/heads/fixture",
            source=revision,
            policy=revision,
            policy_digest=stamp,
            declarations=(),
            output_roots=(),
            entries=(),
        ),
    )
    installer = which("uv")
    assert installer is not None
    prepared = PreparedEnvironment(
        runtime,
        EnvironmentReceipt(
            identity=EnvironmentIdentity(
                capture=stamp,
                source=revision,
                project_digest=stamp,
                lock_digest=stamp,
                policy=revision,
                policy_digest=stamp,
                tools=ProvisionTools(
                    installer=str(Path(installer).resolve(strict=True)),
                    installer_version="fixture",
                    installer_digest=stamp,
                    python=str(python),
                    python_version=sys.version.split()[0],
                    python_digest=stamp,
                    platform=sys.platform,
                ),
            ),
            runtime="environment-fixture1",
            inventory_digest=stamp,
        ),
    )
    return capture, prepared, scratch


@pytest.mark.skipif(
    sys.platform != "linux" and not os.getenv("AITM_REQUIRE_LINUX_CONTAINMENT"),
    reason="requires actual Linux namespaces",
)
def test_linux_containment(tmp_path):
    lane = LinuxLane()
    require_bubblewrap(lane)
    tmp_path = tmp_path.resolve()
    capture, prepared, scratch = resources(tmp_path)
    outside = tmp_path / "undeclared.txt"
    outside.write_bytes(b"synthetic outside file")
    outer = tuple(os.readlink(f"/proc/self/ns/{name}") for name in NAMESPACES)

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        address = listener.getsockname()
        with socket.create_connection(address, timeout=2), listener.accept()[0]:
            pass

        command = shlex.join(
            (
                "uv",
                "run",
                "python",
                "probe.py",
                "child",
                str(prepared.directory),
                str(outside),
                str(scratch),
                str(address[1]),
                *outer,
            )
        )
        launch = lane.command(LaunchResources(capture, prepared, scratch, command))
        assert launch.argv[0] == str(BUBBLEWRAP)
        stdout, stderr = tmp_path / "stdout.log", tmp_path / "stderr.log"
        result = (
            NativeVerificationProcess(timeout=20, stream_limit=32 * 1024)
            .start(launch, stdout, stderr)
            .finish()
        )
        assert result == ProcessResult(0), stderr.read_text()
        listener.setblocking(False)
        with pytest.raises(BlockingIOError):
            listener.accept()

    assert stdout.read_bytes() == b"contained child and descendant\n"
    assert outside.read_bytes() == b"synthetic outside file"
    assert (scratch / "child").read_text() == "confined"
    assert (scratch / "descendant").read_text() == "confined"
