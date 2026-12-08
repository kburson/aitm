"""Qualify the installed uv adapter with a locked loopback wheel."""

from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from subprocess import run
from sys import executable
from threading import Thread
from tomllib import loads
from zipfile import ZipFile

import pytest

from aitm_core.verification import provision as provision_module


@pytest.fixture
def wheel_origin(tmp_path):
    wheels = tmp_path / "http-wheel"
    wheels.mkdir()
    wheel = wheels / "fixture_dep-1.0.0-py3-none-any.whl"
    info = "fixture_dep-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        archive.writestr("fixture_dep.py", "VALUE = 41\n")
        archive.writestr(
            f"{info}/METADATA",
            "Metadata-Version: 2.1\nName: fixture-dep\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{info}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{info}/RECORD",
            f"fixture_dep.py,,\n{info}/METADATA,,\n{info}/WHEEL,,\n{info}/RECORD,,\n",
        )
    hits = []

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, _format, *_arguments):
            pass

        def do_GET(self):
            hits.append(("GET", self.path))
            super().do_GET()

        def do_HEAD(self):
            hits.append(("HEAD", self.path))
            super().do_HEAD()

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(wheels))
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, f"http://127.0.0.1:{server.server_port}/{wheel.name}", hits
    finally:
        if thread.is_alive():
            server.shutdown()
        server.server_close()
        thread.join()


def test_uv_locked_prepare_and_offline_rebuild(tmp_path, wheel_origin):
    """Build from the loopback lock and rebuild offline into an empty environment."""
    uv = provision_module.UV_INSTALLER
    selected = uv.installed()
    assert selected.path == Path(which("uv")).resolve(strict=True)
    assert selected.version.startswith("uv ")
    _server, wheel_url, hits = wheel_origin
    wheel = next((tmp_path / "http-wheel").glob("*.whl"))
    project = tmp_path / "worktree" / "source"
    project.mkdir(parents=True)
    (project / "pyproject.toml").write_text(f"""[project]
name = "capture-fixture"
version = "1.0.0"
requires-python = ">=3.13"
dependencies = ["fixture-dep @ {wheel_url}"]
""")
    python = Path(executable).resolve(strict=True)
    scratch = tmp_path / "installer"
    scratch.mkdir()
    locked = run(
        (
            str(selected.path),
            "--no-config",
            "lock",
            "--no-index",
            "--no-python-downloads",
            "--cache-dir",
            str(tmp_path / "lock-only-cache"),
            "--python",
            str(python),
        ),
        cwd=project,
        env={"PATH": "/usr/bin:/bin", "HOME": str(scratch)},
        capture_output=True,
        check=False,
        timeout=30,
    )
    assert locked.returncode == 0, locked.stderr
    lock = loads((project / "uv.lock").read_text())
    package = next(row for row in lock["package"] if row["name"] == "fixture-dep")
    assert (
        package["wheels"][0]["hash"]
        == f"sha256:{sha256(wheel.read_bytes()).hexdigest()}"
    )

    hits_before_prepare = len(hits)
    prepared = tmp_path / "prepared-venv"
    uv.prepare_locked(selected.path, python, project, prepared, scratch, offline=False)
    assert ("GET", f"/{wheel.name}") in hits[hits_before_prepare:]

    hits_after_prepare = list(hits)
    rebuilt = tmp_path / "rebuilt-venv"
    assert not rebuilt.exists()
    uv.prepare_locked(selected.path, python, project, rebuilt, scratch, offline=True)
    assert hits == hits_after_prepare

    empty_cache = tmp_path / "empty-cache"
    empty_cache.mkdir()
    with pytest.raises(provision_module.ProvisionUnavailable, match="offline.*exit"):
        uv.prepare_locked(
            selected.path,
            python,
            project,
            tmp_path / "miss-venv",
            empty_cache,
            offline=True,
        )
    assert hits == hits_after_prepare
    for environment in (prepared, rebuilt):
        interpreter = environment / "bin" / "python"
        imported = run(
            (
                str(interpreter),
                "-I",
                "-B",
                "-c",
                "import fixture_dep; assert fixture_dep.VALUE == 41",
            ),
            env={"PATH": "/usr/bin:/bin", "HOME": str(scratch)},
            capture_output=True,
            check=False,
            timeout=10,
        )
        assert imported.returncode == 0, imported.stderr
    assert not (project / ".venv").exists()
    assert not (project.parent / ".venv").exists()
    print(
        f"{selected.version}: one locked install, one offline rebuild, "
        f"one offline empty-cache refusal, {len(hits) - len(hits_after_prepare)} offline origin hits"
    )
