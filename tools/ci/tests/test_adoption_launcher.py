"""Small independent launch fixtures. Never execute the fake interpreter."""

import sys
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from tools.qualification import adoption_launcher as guard


def example(*, draft_issuer=None, plan_entry_issuer=None, projection_reader=None):
    print("inventory")
    return 0


def test_keyword_contract():
    guard.check_ports(example)

    def positional(draft_issuer=None, /, **kwargs):
        pass

    for invalid in (
        lambda: None,
        lambda **kwargs: None,
        positional,
        lambda draft_issuer=None, plan_entry_issuer=None: None,
        lambda draft_issuer=None, projection_reader=None: None,
        lambda plan_entry_issuer=None, projection_reader=None: None,
        lambda draft_issuer, projection_reader=None, plan_entry_issuer=None: None,
        lambda other, draft_issuer=None, projection_reader=None, plan_entry_issuer=None: (
            None
        ),
    ):
        with pytest.raises(ValueError, match="interface"):
            guard.check_ports(invalid)


def test_single_read_and_refusals(monkeypatch):
    calls = []
    original = sys.argv

    def read():
        calls.append(tuple(sys.argv))
        return example()

    monkeypatch.setattr(guard, "RESULT", sha256(b"inventory\n").hexdigest())
    receipt = guard.read_once(read)
    assert receipt == guard.RESULT
    assert sys.argv is original
    assert calls == [
        (
            "aitm",
            "--json",
            "migrate",
            "v0",
            "--dry-run",
            "--tip",
            "1ceffa1bd4215a40455e4c72bb43c75fa1520b32",
            "--planning-branch",
            "planning",
            "--default-branch",
            "trunk",
        )
    ]
    for failure in (lambda: 1, lambda: 0):
        with pytest.raises(ValueError, match="read"):
            guard.read_once(failure)
    assert sys.argv is original


def test_import_origin():
    site = Path("/venv/lib/python3.13/site-packages")
    name = "aitm_core/cli/app.py"

    def check(file):
        guard.check_origins(
            {"aitm_core.cli.app": SimpleNamespace(__file__=str(file))}, site, {name}
        )

    check(site / name)
    for wrong in (
        Path("/other") / name,
        site / "other.py",
        site / "aitm_core/wrong.py",
    ):
        with pytest.raises(ValueError, match="import"):
            check(wrong)


def test_isolation_flags(monkeypatch):
    monkeypatch.setattr(sys, "pycache_prefix", None)
    with pytest.raises(ValueError, match="isolation"):
        guard.check_isolation()


@pytest.fixture
def installation(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    bin_dir = root / "bin"
    bin_dir.mkdir()
    python = bin_dir / "python"
    python.write_bytes(b"python")
    python.chmod(0o700)
    launcher = bin_dir / "aitm"
    launcher.write_bytes(f"#!{python}\n".encode() + b"launch")
    launcher.chmod(0o700)
    monkeypatch.setattr(guard, "PYTHON", sha256(b"python").hexdigest())
    monkeypatch.setattr(guard, "LAUNCHER", sha256(b"launch").hexdigest())
    pkg = root / "lib/python3.13/site-packages/aitm_core"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_bytes(b"content")
    wheel = root / "aitm_core-0.whl"
    with ZipFile(wheel, "w") as archive:
        archive.writestr("aitm_core/__init__.py", b"content")
    monkeypatch.setattr(
        guard, "WHEELS", {wheel.name: sha256(wheel.read_bytes()).hexdigest()}
    )
    return root, pkg


def test_verified_files_repeat(installation):
    root, pkg = installation
    (pkg / "__pycache__").mkdir()
    (pkg / "__pycache__/ignored.pyc").write_bytes(b"ignored")
    assert guard.verify_packages(pkg.parent, root) == {"aitm_core/__init__.py"}
    assert guard.verify_launcher(root) == guard.verify_launcher(root)


def test_refuse_before_dispatch(installation, monkeypatch):
    root, pkg = installation
    monkeypatch.setattr(guard, "check_isolation", lambda: None)
    monkeypatch.setattr(
        guard, "dispatch", lambda *args: pytest.fail("unexpected dispatch")
    )

    def refused(reason):
        with pytest.raises(ValueError, match=reason):
            guard.qualify(root, root)

    for path, reason in (
        (root / "bin/python", "interpreter"),
        (root / "bin/aitm", "launcher"),
        (root / "aitm_core-0.whl", "wheel"),
        (pkg / "__init__.py", "payload"),
    ):
        raw = path.read_bytes()
        path.write_bytes(raw + b"changed")
        refused(reason)
        path.write_bytes(raw)
    extra = pkg / "unreviewed.pyc"
    extra.touch()
    refused("payload")
    extra.unlink()
    original = pkg / "__init__.py"
    original.unlink()
    refused("payload")
    original.symlink_to(root / "bin/python")
    refused("payload")


def test_selected_process_is_explicit(monkeypatch):
    root = Path("/selection")
    seen = []

    def observe(executable, args):
        seen.append((executable, args))
        raise SystemExit

    monkeypatch.setattr(guard.os, "execv", observe)
    with pytest.raises(SystemExit):
        guard.dispatch(root, Path("/wheels"), None, set())
    ((executable, args),) = seen
    assert executable == root / "bin/python"
    assert args[:6] == [
        str(executable),
        "-I",
        "-S",
        "-B",
        "-X",
        "pycache_prefix=/dev/null",
    ]
    assert args[-3:] == [str(root), "/wheels", "--selected"]


def test_shadow_refused_before_import(monkeypatch):
    monkeypatch.setattr(sys, "executable", "/selection/bin/python")
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setattr(
        guard, "find_spec", lambda name: SimpleNamespace(origin="/wrong")
    )
    monkeypatch.setattr(
        guard, "import_module", lambda name: pytest.fail("shadow loaded")
    )
    with pytest.raises(ValueError, match="import"):
        guard.dispatch(Path("/selection"), Path("/wheels"), Path("/site"), set())
