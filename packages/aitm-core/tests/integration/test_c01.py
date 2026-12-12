"""Exercise installed wheel startup and entry-point loading outside the checkout."""

import json
import os
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile

import pytest

PACKAGE = Path(__file__).resolve().parents[2]


def invoke(*args, cwd, env=None):
    return subprocess.run(
        [os.fspath(arg) for arg in args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture(scope="module")
def installed(tmp_path_factory):
    work = tmp_path_factory.mktemp("wheel")
    assert not work.resolve().is_relative_to(PACKAGE.parents[1])
    if preinstalled := os.getenv("AITM_C59_PREINSTALLED"):
        bin_dir = Path(preinstalled).resolve(strict=True)
        prefix = Path(sys.prefix).resolve(strict=True)
        runtime = distribution("aitm-core")
        launcher = (bin_dir / "aitm").resolve(strict=True)
        assert bin_dir == Path(sys.executable).parent.resolve(strict=True)
        assert launcher.is_relative_to(prefix)
        assert launcher in {
            runtime.locate_file(path).resolve() for path in runtime.files
        }
        direct_url = json.loads(runtime.read_text("direct_url.json") or "{}")
        assert not direct_url.get("dir_info", {}).get("editable")
        return work, bin_dir
    wheels = work / "wheels"
    environment = work / "venv"
    built = invoke("uv", "build", "--wheel", "--out-dir", wheels, PACKAGE, cwd=work)
    assert built.returncode == 0, built.stderr
    created = invoke("uv", "venv", "--python", sys.executable, environment, cwd=work)
    assert created.returncode == 0, created.stderr
    (wheel,) = wheels.glob("aitm_core-*.whl")
    bin_dir = environment / "bin"
    requirements = work / "runtime.txt"
    exported = invoke(
        "uv",
        "export",
        "--locked",
        "--no-dev",
        "--no-emit-workspace",
        "--package",
        "aitm-core",
        "--no-header",
        "--output-file",
        requirements,
        cwd=PACKAGE,
    )
    assert exported.returncode == 0, exported.stderr
    installed = invoke(
        "uv",
        "pip",
        "install",
        "--python",
        bin_dir / "python",
        "--requirement",
        requirements,
        cwd=work,
    )
    assert installed.returncode == 0, installed.stderr
    installed = invoke(
        "uv",
        "pip",
        "install",
        "--python",
        bin_dir / "python",
        "--no-deps",
        wheel,
        cwd=work,
    )
    assert installed.returncode == 0, installed.stderr
    return work, bin_dir


def installed_env(bin_dir):
    env = {**os.environ, "PATH": os.fspath(bin_dir), "PYTHONNOUSERSITE": "1"}
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    return env


def test_installed_entrypoint(installed):
    work, bin_dir = installed
    env = installed_env(bin_dir)
    help_run = invoke(bin_dir / "aitm", "--help", cwd=work, env=env)
    assert help_run.returncode == 0, help_run.stderr
    assert "AITM Core workflow commands." in help_run.stdout
    script = """
import pathlib, subprocess, sys

def external_call(*args, **kwargs):
    raise AssertionError("external call during import")

subprocess.Popen = external_call
def audit(event, args):
    if event.startswith("socket.") or event in ("os.system", "os.posix_spawn", "os.exec"):
        raise AssertionError("external call during import")

sys.addaudithook(audit)
import aitm_core
import aitm_core.cli.app
assert pathlib.Path(aitm_core.__file__).is_relative_to(pathlib.Path(sys.prefix))
assert not any(name.startswith("aitm_core.cli.") and name.rsplit(".",1)[-1] not in
               {"app", "catalog"} for name in sys.modules)
"""
    probe = invoke(bin_dir / "python", "-I", "-c", script, cwd=work, env=env)
    assert probe.returncode == 0, probe.stderr


def test_installed_extension_declaration(installed):
    work, bin_dir = installed
    wheel = work / "fixture_extension-1.0.0-py3-none-any.whl"
    metadata = "fixture_extension-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        archive.writestr(
            "fixture_extension.py",
            """
from aitm_core.ext.api import Extension

def unexpected_factory():
    raise AssertionError("metadata discovery invoked the extension factory")

def manifest():
    return Extension(
        name="fixture", namespace="fixture", version="1.0.0",
        requires_core=">=0.1", cli_factory=unexpected_factory,
    )
""",
        )
        archive.writestr(
            f"{metadata}/METADATA",
            "Metadata-Version: 2.1\nName: fixture-extension\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{metadata}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{metadata}/entry_points.txt",
            "[aitm.extensions]\nfixture = fixture_extension:manifest\n",
        )
        archive.writestr(f"{metadata}/RECORD", "")

    installed_extension = invoke(
        "uv",
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--python",
        bin_dir / "python",
        wheel,
        cwd=work,
    )
    assert installed_extension.returncode == 0, installed_extension.stderr

    script = """
import sys
from importlib.metadata import distribution
from pathlib import Path

from aitm_core.ext.discovery import installed_declarations

assert "fixture_extension" not in sys.modules
declaration, = installed_declarations()
assert declaration.name == "fixture"
assert declaration.version == "1.0.0"
assert callable(declaration.cli_factory)
location = Path(sys.modules["fixture_extension"].__file__)
assert location.is_relative_to(Path(sys.prefix))
"""
    result = invoke(
        bin_dir / "python", "-I", "-c", script, cwd=work, env=installed_env(bin_dir)
    )
    assert result.returncode == 0, result.stdout + result.stderr
