"""Exercise the legacy adapter at the real Git and installed CLI boundaries."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest

from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.models.migration_kind import ResolvedKind

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "v0"


def git(checkout: Path, *args: str) -> str:
    return subprocess.check_output(
        ("git", "-C", checkout, *args), text=True, stderr=subprocess.PIPE
    ).strip()


@pytest.fixture
def legacy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, str]:
    checkout = tmp_path / "legacy"
    shutil.copytree(FIXTURE / ".aitm", checkout / ".aitm")
    git(checkout, "init", "-b", "planning")
    git(checkout, "add", ".aitm")
    git(
        checkout,
        "-c",
        "user.name=C46 fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-m",
        "Legacy migration fixture",
    )
    monkeypatch.chdir(checkout)
    return checkout, git(checkout, "rev-parse", "HEAD")


def test_actual_v0(legacy: tuple[Path, str]) -> None:
    checkout, tip = legacy
    inventory = inventory_v0(tip)
    mapped = map_v0(inventory)

    assert inventory.input_tip == tip
    assert mapped == map_v0(inventory_v0(tip))
    manifest = json.loads((FIXTURE / "manifest.json").read_text())
    assert len(inventory.files) == len(manifest["files"])
    for file in manifest["files"]:
        assert (
            sha256((checkout / file["source_path"]).read_bytes()).hexdigest()
            == file["fixture_sha256"]
        )

    state_rows = [
        row
        for row in mapped.events
        if row.story == 1 and row.event_type == "core.state.entered"
    ]
    assert [row.data["state"] for row in state_rows] == ["backlog", "refine"]
    assert all(row.actor.on_behalf_of == "fixture" for row in state_rows)
    assert any(row.story is None for row in mapped.events)
    assert any(
        row.event_type == "core.estimate.set" and row.data["phase"] == "decomposition"
        for row in mapped.events
    )
    assert any((row.story, row.prerequisite) == (53, 2) for row in mapped.dependencies)
    assert any(row.event_type == "optional.example.updated" for row in mapped.opaque)
    assert len({row.identity for row in mapped.events}) == len(mapped.events)


def test_actual_v0_kind(legacy: tuple[Path, str]) -> None:
    checkout, tip = legacy

    mapped = map_v0(inventory_v0(tip))

    for story in (1, 2):
        entry = next(row for row in mapped.stories if row.story == story)
        assert isinstance(entry.kind, ResolvedKind)
        assert entry.kind.kind == "epic"
        relative_path = f".aitm/stories/000/{story}/story.md"
        assert entry.kind.provenance.header_path == relative_path
        assert (
            entry.kind.provenance.raw_digest
            == sha256((checkout / relative_path).read_bytes()).hexdigest()
        )
    assert all(row.event_type != "core.kind.changed" for row in mapped.events)


def fingerprint(checkout: Path) -> dict[str, str]:
    return {
        entry.relative_to(checkout).as_posix(): sha256(entry.read_bytes()).hexdigest()
        for entry in checkout.rglob("*")
        if entry.is_file()
    }


def test_installed_dry_run_preserves_repository(legacy: tuple[Path, str]) -> None:
    checkout, tip = legacy
    refs = git(checkout, "show-ref")
    before = fingerprint(checkout)

    result = subprocess.run(
        (
            sys.executable,
            "-c",
            "from aitm_core.cli.app import main; main()",
            "migrate",
            "v0",
            "--dry-run",
            "--tip",
            tip,
        ),
        capture_output=True,
        text=True,
        check=True,
    )

    report = json.loads(result.stdout)
    assert report["input_tip"] == tip
    assert report["predicted_output"]["status"] == "unavailable"
    assert report["predicted_output"]["payload_tree_hash"] is None
    assert report["inventory"]["files"]
    assert report["transformations"]
    assert git(checkout, "show-ref") == refs
    assert fingerprint(checkout) == before
