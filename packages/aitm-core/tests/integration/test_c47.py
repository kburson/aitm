"""Qualify the installed adoption preparation over isolated native repositories."""

import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

from tests.support.c07 import settings_at


def git(checkout: Path, *args: str) -> str:
    return subprocess.check_output(("git", "-C", checkout, *args), text=True).strip()


def commit(checkout: Path, message: str) -> str:
    git(checkout, "add", ".")
    git(
        checkout,
        "-c",
        "user.name=C47 fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-m",
        message,
    )
    return git(checkout, "rev-parse", "HEAD")


def prepare(checkout: Path, tip: str, *extras: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (
            sys.executable,
            "-c",
            "from aitm_core.cli.app import main; raise SystemExit(main())",
            "migrate",
            "v0",
            "--prepare",
            "--expected-tip",
            tip,
            "--default-branch",
            "trunk",
            *extras,
        ),
        cwd=checkout,
        capture_output=True,
        text=True,
        check=False,
    )


def legacy_repository(checkout: Path) -> tuple[str, str]:
    checkout.mkdir()
    git(checkout, "init", "-b", "trunk")
    template = settings_at("a" * 40).replace(
        'branch = "records"', 'branch = "planning"'
    )
    (checkout / ".aitm.toml").write_text(template)
    code = commit(checkout, "Code policy template")
    git(checkout, "switch", "--orphan", "planning")
    folder = checkout / ".aitm/stories/000/1"
    folder.mkdir(parents=True)
    (folder / "story.md").write_text(
        "---\nschema: aitm.story/v0\nid: 1\nkind: epic\n---\n\n# Fixture\n"
    )
    return code, commit(checkout, "Legacy root")


def repository_bytes(checkout: Path) -> dict[str, str]:
    return {
        entry.relative_to(checkout).as_posix(): sha256(entry.read_bytes()).hexdigest()
        for entry in checkout.rglob("*")
        if entry.is_file()
        and not entry.relative_to(checkout).as_posix().startswith(".git/aitm/")
    }


def test_adoption_identity(tmp_path: Path) -> None:
    checkout = tmp_path / "source"
    _, root = legacy_repository(checkout)
    before = repository_bytes(checkout)
    first_run = prepare(checkout, root)
    assert first_run.returncode == 0, first_run.stderr
    first = json.loads(first_run.stdout)
    assert first == json.loads(prepare(checkout, root).stdout)
    assert repository_bytes(checkout) == before
    assert first["configuration"]["store"]["uuid"] == first["store_uuid"]
    assert first["configuration"]["store"]["legacy_root"]["approved_tip"] == root
    assert first["configuration"]["providers"]["numbering_namespace"] == "fixture-ids"

    clone = tmp_path / "clone"
    git(tmp_path, "clone", "--no-local", str(checkout), str(clone))
    git(clone, "branch", "trunk", "origin/trunk")
    cloned = json.loads(prepare(clone, root).stdout)
    assert cloned["store_uuid"] == first["store_uuid"]
    assert cloned["adoption_id"] == first["adoption_id"]

    (checkout / ".aitm/stories/000/1/story.md").write_text(
        "---\nschema: aitm.story/v0\nid: 1\nkind: epic\n---\n\n# Updated fixture\n"
    )
    later = commit(checkout, "Advance legacy tip")
    revised = json.loads(prepare(checkout, later).stdout)
    assert revised["store_uuid"] == first["store_uuid"]
    assert revised["adoption_id"] == first["adoption_id"]
    assert revised["migration_id"] != first["migration_id"]
    assert revised["expected_tip"] == later
    journal = next((checkout / ".git/aitm").glob("adoption-v0-*.json"))
    saved = journal.read_bytes()
    stale = prepare(checkout, root)
    assert stale.returncode == 2
    assert "differs from the expected tip" in stale.stderr
    conflict = prepare(checkout, later, "--allow-deviation", "different-local-option")
    assert conflict.returncode == 2
    assert "different private proposal" in conflict.stderr
    assert journal.read_bytes() == saved
    assert git(checkout, "rev-parse", "refs/heads/planning") == later


def test_committed_declaration_overrides_local_numbering(tmp_path: Path) -> None:
    checkout = tmp_path / "source"
    _, root = legacy_repository(checkout)
    local = json.loads(prepare(checkout, root).stdout)
    git(checkout, "switch", "trunk")
    path = checkout / ".aitm.toml"
    text = path.read_text().replace("fixture-ids", "committed-fixture-ids")
    text = text.replace('backlog = "local"', 'backlog = "github"')
    text = text.replace("fixture-store", local["store_uuid"]).replace("a" * 40, root)
    path.write_text(
        text + "\n[store.legacy_root]\n"
        f'root_commit = "{root}"\napproved_tip = "{root}"\n'
        'adapter_version = "aitm-v0/v1"\nallowed_deviations = ["fixture-deviation"]\n'
    )
    code = commit(checkout, "Select committed declaration")
    before = repository_bytes(checkout)

    result = prepare(checkout, root)
    assert result.returncode == 0, result.stderr
    selected = json.loads(result.stdout)

    assert selected["authority"] == "committed"
    assert selected["code_revision"] == code
    assert selected["adoption_id"] == local["adoption_id"]
    assert (
        selected["configuration"]["providers"]["numbering_namespace"]
        == "committed-fixture-ids"
    )
    assert selected["configuration"]["store"]["legacy_root"]["allowed_deviations"] == [
        "fixture-deviation"
    ]
    assert selected["issuance"] == "unavailable"
    assert repository_bytes(checkout) == before

    journal = next((checkout / ".git/aitm").glob("adoption-v0-*.json"))
    saved = journal.read_bytes()
    git(checkout, "switch", "planning")
    legacy_header = checkout / ".aitm/stories/000/1/story.md"
    legacy_header.write_text(legacy_header.read_text() + "\nLater input.\n")
    later = commit(checkout, "Advance planning after declaration")
    renewal = prepare(checkout, later)
    assert renewal.returncode == 2
    retained = json.loads(renewal.stderr)
    assert retained["renewal_required"]
    assert retained["expected_tip"] == root
    assert retained["configuration"] == selected["configuration"]
    assert journal.read_bytes() == saved

    git(checkout, "switch", "trunk")
    path.write_text("[store\n")
    commit(checkout, "Malformed committed declaration")
    rejected = prepare(checkout, later)
    assert rejected.returncode == 3
    assert journal.read_bytes() == saved


def test_rename_and_retained_fork_keep_identified_store(tmp_path: Path) -> None:
    checkout = tmp_path / "source"
    _, root = legacy_repository(checkout)
    original = json.loads(prepare(checkout, root).stdout)
    journal = next((checkout / ".git/aitm").glob("adoption-v0-*.json"))

    git(checkout, "branch", "-m", "renamed")
    renamed_result = prepare(checkout, root, "--planning-branch", "renamed")
    assert renamed_result.returncode == 0, renamed_result.stderr
    renamed = json.loads(renamed_result.stdout)
    assert renamed["adoption_id"] == original["adoption_id"]
    assert renamed["store_uuid"] == original["store_uuid"]
    assert renamed["planning_ref"] == "refs/heads/renamed"

    clone = tmp_path / "fork"
    git(tmp_path, "clone", "--no-local", str(checkout), str(clone))
    git(clone, "branch", "trunk", "origin/trunk")
    git(clone, "branch", "-m", "fork-planning")
    fork_result = prepare(
        clone,
        root,
        "--planning-branch",
        "fork-planning",
        "--retained-proposal",
        str(journal),
    )
    assert fork_result.returncode == 0, fork_result.stderr
    fork = json.loads(fork_result.stdout)
    assert fork["store_uuid"] == original["store_uuid"]
    assert fork["adoption_id"] == original["adoption_id"]


def test_installed_anchor_refuses_alternate_code_branch(tmp_path: Path) -> None:
    checkout = tmp_path / "source"
    default_tip, root = legacy_repository(checkout)
    git(checkout, "branch", "other-code", "trunk")
    state = checkout / ".git/aitm"
    state.mkdir()
    descriptor = state / "installation.json"
    descriptor.write_text(
        json.dumps(
            {
                "anchor": {
                    "store_uuid": "fixture-store",
                    "code_default_ref": "refs/heads/trunk",
                    "planning_ref": "refs/heads/planning",
                    "planning_remote": None,
                    "root_commit": root,
                },
                "accepted_revision": default_tip,
                "code_repository": "fixture-code",
                "planning_repository": "fixture-records",
                "bootstrap_source": "explicit-default",
                "issuer": {
                    "backlog": "local",
                    "backlog_repository": "fixture-issues",
                    "numbering_namespace": "fixture-ids",
                },
                "code_remote": None,
                "code_remote_ref": None,
                "legacy_root": None,
            }
        )
    )

    wrong = prepare(checkout, root, "--default-branch", "other-code")

    assert wrong.returncode == 2
    assert "installed legacy anchor" in wrong.stderr
    assert not list(state.glob("adoption-v0-*.json"))
