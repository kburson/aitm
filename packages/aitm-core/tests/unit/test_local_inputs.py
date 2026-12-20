"""Local read preflight must fail before any hosted work on a bad selection."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock
from zipfile import ZipFile

import pytest


@pytest.fixture
def local(tmp_path, monkeypatch):
    from aitm_core.local_checks import inputs as m

    site = tmp_path / "site"
    wheels = tmp_path / "wheels"
    wheels.mkdir()
    modules = {}
    for name in ("aitm_core", "aitm_github"):
        module = site / name / "__init__.py"
        module.parent.mkdir(parents=True)
        module.write_text("installed")
        modules[name] = str(module)
        with ZipFile(wheels / f"{name}-1.whl", "w") as z:
            z.write(module, f"{name}/__init__.py")
    manifest = tmp_path / "manifest.json"
    python = Path(sys.executable)
    cli = tmp_path / "venv/bin" / "aitm"
    cli.parent.mkdir(parents=True)
    cli.write_text("launcher")
    manifest.write_text(
        json.dumps(
            dict(
                revision="b" * 40,
                tree="c" * 40,
                executable=str(python),
                site=str(site),
                wheels={p.name: m.digest(p) for p in wheels.iterdir()},
                modules=modules,
            )
        )
    )
    monkeypatch.setattr(m, "installed_modules", lambda: modules)
    repo = Mock()
    repo.read_head.return_value = "b" * 40
    repo.commit_tree_oid.return_value = "c" * 40
    repo.is_ancestor.return_value = True
    repo.is_commit.return_value = True
    repo.require_direct_ref.side_effect = lambda ref: (
        ("a" if ref.endswith("trunk") else "d") * 40
    )
    repo._git.side_effect = lambda *args: (
        b"git@github.com:kburson/aitm.git\n" if "remote" in args else b""
    )
    repo.read_blobs.return_value = {
        "aitm.user.toml": b'[store]\nuuid="project"\nrepository="kburson/aitm"\ncode_repository="kburson/aitm"\nbranch="planning"\ntrunk="trunk"\nremote="origin"\n[extensions]\nenabled=["github"]'
    }
    monkeypatch.setattr(m, "ReadRepository", lambda *a, **kw: repo)
    pin = m.Build(manifest, m.digest(manifest), m.digest(python), m.digest(cli))
    selection = m.Selection(
        tmp_path, pin, "project", 42, "a" * 40, "d" * 40, "b" * 40, "c" * 40
    )
    reader = Mock()
    reader.read.return_value = Mock(repository_id=42, trunk="a" * 40, planning="d" * 40)
    return m, repo, selection, reader


def test_verified_selection(local):
    m, repo, s, reader = local
    assert m.observe(s, reader).hosted is reader.read.return_value
    reader.read.assert_called_once_with()


@pytest.mark.parametrize(
    "fault",
    [
        "origin",
        "dirty",
        "head",
        "tree",
        "policy",
        "missing",
        "ancestry",
        "manifest",
        "python",
        "launcher",
        "wheel",
        "module",
        "extra",
        "ref",
        "import",
    ],
)
def test_preflight_blocks_hosted_access(local, fault, monkeypatch):
    m, repo, s, reader = local
    if fault == "origin":
        repo._git.side_effect = lambda *args: b"other\n"
    if fault == "dirty":
        repo._git.side_effect = lambda *args: (
            b"dirty" if "status" in args else b"git@github.com:kburson/aitm.git\n"
        )
    if fault == "head":
        repo.read_head.return_value = "f" * 40
    if fault == "tree":
        repo.commit_tree_oid.return_value = "f" * 40
    if fault == "policy":
        s = replace(s, project="other")
    if fault == "missing":
        repo.is_commit.return_value = False
    if fault == "ancestry":
        repo.is_ancestor.return_value = False
    if fault == "manifest":
        s.build.manifest.write_text("{}")
    if fault == "python":
        s = replace(s, build=replace(s.build, python_digest="wrong"))
    if fault == "launcher":
        (s.root / "venv/bin/aitm").write_text("other")
    if fault == "wheel":
        next((s.root / "wheels").iterdir()).write_text("bad")
    if fault == "module":
        (s.root / "site/aitm_core/__init__.py").write_text("bad")
    if fault == "extra":
        (s.root / "site/aitm_core/unexpected.py").write_text("bad")
    if fault == "ref":
        repo.require_direct_ref.side_effect = None
        repo.require_direct_ref.return_value = "e" * 40
    if fault == "import":
        monkeypatch.setattr(m, "installed_modules", lambda: {})
    with pytest.raises((m.Conflict, m.Unavailable)):
        m.observe(s, reader)
    reader.read.assert_not_called()


@pytest.mark.parametrize("field", ["repository_id", "trunk", "planning"])
def test_hosted_drift(local, field):
    m, repo, s, reader = local
    setattr(reader.read.return_value, field, "other")
    with pytest.raises(m.Conflict):
        m.observe(s, reader)


def test_manifest_must_still_match_after_hosted_read(local):
    m, repo, s, reader = local

    def swap():
        s.build.manifest.write_text("{}")
        return reader.read.return_value

    reader.read.side_effect = swap
    with pytest.raises(m.Conflict):
        m.observe(s, reader)


def test_malformed_extension_policy(local):
    m, repo, s, reader = local
    blobs = repo.read_blobs.return_value
    blobs["aitm.user.toml"] = blobs["aitm.user.toml"].replace(
        b'["github"]', b'"github"'
    )
    with pytest.raises(m.Conflict):
        m.observe(s, reader)
    reader.read.assert_not_called()
