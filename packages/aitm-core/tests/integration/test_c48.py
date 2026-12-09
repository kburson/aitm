"""Qualify exact preview and cutover over real temporary planning refs."""

import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest

from aitm_core.migration import apply as migration
from aitm_core.migration.apply import apply_installed_cutover
from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.models.config import BacklogIssuer
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.refs import GitRefAdapter
from aitm_core.store.validation import validate_history
from tests.integration.test_c47 import commit, git, legacy_repository, prepare
from tests.support.c07 import WORKFLOW

TIMESTAMP = "2026-01-01T12:00:00.123456789Z"
SNAPSHOT = b"---\nschema: aitm.design/v0\n---\n\n# Fixture policy\n"
SOURCE = ".aitm/stories/000/1/design/example.md"
RECEIPT = ".aitm/migration-receipt.json"
PROFILE = b"""schema = "aitm.workflow/v1"
id = "fixture"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "done"
non_delivery = "done"
reopen_design = "backlog"
reopen_plan = "refine"

[recovery]
design_rework = "backlog"
implementation_rework = "refine"
trip = "refine"
scope_pivot = "refine"

[[states]]
id = "backlog"
label = "Backlog"

[[states]]
id = "refine"
label = "Refine"

[[states]]
id = "done"
label = "Done"
"""


def migrate(checkout: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (
            sys.executable,
            "-c",
            "from aitm_core.cli.app import main; raise SystemExit(main())",
            "migrate",
            "v0",
            "--default-branch",
            "trunk",
            *args,
        ),
        cwd=checkout,
        capture_output=True,
        text=True,
        check=False,
    )


def declared_fixture(
    checkout: Path, *, unresolved: bool = False, source_claim: str | None = None
) -> tuple[str, StoreAnchor]:
    _, root = legacy_repository(checkout)
    git(checkout, "config", "user.name", "Cutover fixture")
    git(checkout, "config", "user.email", "cutover@example.invalid")
    source = checkout / SOURCE
    source.parent.mkdir()
    source.write_bytes(SNAPSHOT)
    (checkout / "README.md").write_text("# Legacy planning instructions\n")
    kind = "unknown" if unresolved else "epic"
    header = source.parents[1] / "story.md"
    header.write_text(
        f"---\nschema: aitm.story/v0\nid: 1\nkind: {kind}\n"
        f'state: refine\nissue: "https://example.invalid/issues/1"\ncreated: "{TIMESTAMP}"\n'
        "---\n\n# Fixture epic\n\n"
        "## User story\n\nAs a fixture operator\nI want a cutover\nSo that I can replay history\n\n"
        "## Scope\n\nUse only fixture repositories.\n\n"
        "<details><summary>Generated state</summary>\n\nSkip this.\n</details>\n"
    )
    docs = checkout / "docs"
    docs.mkdir()
    (docs / "proof.md").write_bytes(b"# Pinned supporting document\n")
    publication = (
        commit(checkout, "Retain the original source publication")
        if source_claim
        else None
    )
    events = [
        (
            "core.story.graduated",
            {"from": SOURCE, "issue": "https://example.invalid/issues/1"},
        ),
        ("core.state.entered", {"from": None, "state": "backlog"}),
        ("core.state.entered", {"from": "backlog", "state": "refine"}),
        (
            "core.doc.accepted",
            {
                "path": SOURCE,
                "role": "design",
                "raw_digest": sha256(SNAPSHOT).hexdigest(),
                "review": "fixture-review",
            },
        ),
    ]
    (source.parents[1] / "events.jsonl").write_text(
        "".join(
            json.dumps(
                {
                    "v": 0,
                    "ts": TIMESTAMP,
                    "type": name,
                    "story": 1,
                    "actor": {"kind": "agent", "harness": "fixture"},
                    "data": data,
                    **(
                        {
                            "provenance": {
                                "source_publication": publication,
                                "source_digest": source_claim,
                            }
                        }
                        if name == "core.story.graduated" and source_claim
                        else {}
                    ),
                }
            )
            + "\n"
            for name, data in events
        )
    )
    tip = commit(checkout, "Retain exact legacy input")
    proposed = prepare(checkout, tip)
    assert proposed.returncode == 0, proposed.stderr
    proposal = json.loads(proposed.stdout)

    git(checkout, "switch", "trunk")
    config_path = checkout / ".aitm.toml"
    raw = (
        config_path.read_text()
        .replace("fixture-store", proposal["store_uuid"])
        .replace("a" * 40, root)
    )
    config_path.write_text(
        raw + "\n[store.legacy_root]\n"
        f'root_commit = "{root}"\napproved_tip = "{tip}"\n'
        'adapter_version = "aitm-v0/v1"\nallowed_deviations = []\n'
    )
    workflow = checkout / WORKFLOW
    workflow.parent.mkdir(parents=True, exist_ok=True)
    workflow.write_bytes(PROFILE)
    commit(checkout, "Commit exact adoption declaration")
    return tip, StoreAnchor(
        store_uuid=proposal["store_uuid"],
        root_commit=root,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote=None,
    )


def repository_bytes(checkout: Path) -> dict[str, str]:
    return {
        file.relative_to(checkout).as_posix(): sha256(file.read_bytes()).hexdigest()
        for file in checkout.rglob("*")
        if file.is_file()
    }


def test_cutover_cas(tmp_path: Path) -> None:
    checkout = tmp_path / "fixture"
    tip, anchor = declared_fixture(checkout)
    before = repository_bytes(checkout)
    preview = migrate(checkout, "--dry-run", "--tip", tip)
    assert preview.returncode == 0, preview.stderr
    predicted = json.loads(preview.stdout)["predicted_output"]
    assert predicted["status"] == "available"
    assert repository_bytes(checkout) == before

    applied = migrate(checkout, "--apply", "--expected-tip", tip)
    assert applied.returncode == 0, applied.stderr
    result = json.loads(applied.stdout)
    landed = git(checkout, "rev-parse", "refs/heads/planning")
    assert result["landed"] == landed and landed != tip
    receipt = json.loads(git(checkout, "show", f"{landed}:{RECEIPT}"))
    assert predicted["payload_tree_hash"] == receipt["payload_tree_hash"]
    assert receipt["input_tip"] == tip
    assert receipt["input_hashes"][SOURCE] == sha256(SNAPSHOT).hexdigest()
    assert RECEIPT not in predicted["file_hashes"]

    repository = Repository(checkout, anchor.planning_ref)
    blobs = repository.read_blobs(
        repository.commit_tree_oid(landed), tuple(predicted["file_hashes"])
    )
    assert all(data is not None for data in blobs.values())
    assert {
        path: sha256(data).hexdigest() for path, data in blobs.items()
    } == predicted["file_hashes"]
    assert blobs[SOURCE] == SNAPSHOT
    assert list(blobs.values()).count(SNAPSHOT) >= 2
    story = blobs[".aitm/stories/000/1/story.md"]
    assert b"# Fixture epic" in story
    assert b"As a fixture operator" in story
    assert b"Skip this." not in story
    assert b"design/example.md" in story
    events = [
        json.loads(row)
        for row in blobs[".aitm/stories/000/1/events.jsonl"].splitlines()
    ]
    assert events[0]["data"]["source_digest"] == sha256(SNAPSHOT).hexdigest()
    assert any(row["type"] == "core.description.set" for row in events)
    proof = b"# Pinned supporting document\n"
    digest = sha256(proof).hexdigest()
    assert receipt["input_hashes"]["docs/proof.md"] == digest
    assert blobs[f".aitm/migration/legacy-input/{digest}.txt"] == proof
    assert (
        blobs[".aitm/stories/000/1/evidence/migration/legacy-story.md"]
        == (
            git(checkout, "show", f"{tip}:.aitm/stories/000/1/story.md") + "\n"
        ).encode()
    )
    assert b"# Legacy planning instructions" in blobs[".aitm/README.md"]
    assert "README.md" not in blobs
    assert (
        validate_history(anchor, landed, repository=repository).outcome
        is LocalOutcome.COMPLETED
    )

    replay = migrate(checkout, "--apply", "--expected-tip", tip)
    assert replay.returncode == 0, replay.stderr
    assert json.loads(replay.stdout)["landed"] == landed
    assert git(checkout, "rev-parse", "refs/heads/planning") == landed


def test_cutover_refuses_checkout_and_required_unresolved_kind(tmp_path: Path) -> None:
    checked_out = tmp_path / "checked-out"
    tip, _ = declared_fixture(checked_out)
    git(checked_out, "switch", "planning")
    held = migrate(checked_out, "--apply", "--expected-tip", tip)
    assert held.returncode != 0
    assert git(checked_out, "rev-parse", "refs/heads/planning") == tip

    unresolved = tmp_path / "unresolved"
    tip, _ = declared_fixture(unresolved, unresolved=True)
    preview = migrate(unresolved, "--dry-run", "--tip", tip)
    assert preview.returncode == 0
    assert json.loads(preview.stdout)["predicted_output"]["status"] == "unavailable"
    held = migrate(unresolved, "--apply", "--expected-tip", tip)
    assert held.returncode != 0
    assert git(unresolved, "rev-parse", "refs/heads/planning") == tip


@pytest.mark.parametrize("matches", (False, True))
def test_cutover_checks_a_historical_graduation_digest(
    tmp_path: Path, matches: bool
) -> None:
    checkout = tmp_path / "declared-digest"
    claim = sha256(SNAPSHOT).hexdigest() if matches else "f" * 64
    tip, anchor = declared_fixture(checkout, source_claim=claim)
    applied = migrate(checkout, "--apply", "--expected-tip", tip)
    assert applied.returncode == 0, applied.stderr
    landed = json.loads(applied.stdout)["landed"]
    stream = git(checkout, "show", f"{landed}:.aitm/stories/000/1/events.jsonl")
    graduation = json.loads(stream.splitlines()[0])["data"]
    if matches:
        assert graduation["source_id"] == SOURCE
        assert graduation["source_digest"] == claim
    else:
        assert graduation["source_id"] == ".aitm/stories/000/1/events.jsonl#L1"
        assert graduation["source_digest"] != claim
    assert git(checkout, "rev-parse", anchor.planning_ref) == landed


def test_cutover_rejects_forged_planning_history(tmp_path: Path) -> None:
    checkout = tmp_path / "forged"
    tip, anchor = declared_fixture(checkout)
    applied = migrate(checkout, "--apply", "--expected-tip", tip)
    assert applied.returncode == 0, applied.stderr
    landed = json.loads(applied.stdout)["landed"]
    repository = Repository(checkout, anchor.planning_ref)
    approved = repository.read_tree(tip)
    migrated = repository.read_tree(landed)
    paths = tuple(
        row.split(b"\t", 1)[1].decode()
        for row in repository.read_tree_entries(migrated.tree).split(b"\0")
        if row
    )
    writes = repository.read_blobs(migrated.tree, paths)
    old_paths = tuple(
        row.split(b"\t", 1)[1].decode()
        for row in repository.read_tree_entries(approved.tree).split(b"\0")
        if row
    )
    writes.update({path: None for path in old_paths if path not in writes})
    extension = repository.create_commit(approved, {}, "extra legacy commit")
    forged_payload = repository.create_commit(
        approved, {**writes, ".aitm/README.md": b"# Forged payload\n"}, "wrong payload"
    )
    forged_receipt = repository.create_commit(
        approved, {**writes, RECEIPT: b"{}\n"}, "wrong receipt"
    )
    forged_extension = repository.create_commit(extension, writes, "extra prefix")
    for candidate in (extension, forged_payload, forged_receipt, forged_extension):
        assert (
            validate_history(anchor, candidate.revision, repository=repository).outcome
            is not LocalOutcome.COMPLETED
        )
    assert git(checkout, "rev-parse", anchor.planning_ref) == landed


def test_cutover_rejects_an_unapproved_empty_subtree(tmp_path: Path) -> None:
    checkout = tmp_path / "empty-subtree"
    tip, anchor = declared_fixture(checkout)
    applied = migrate(checkout, "--apply", "--expected-tip", tip)
    assert applied.returncode == 0, applied.stderr
    landed = json.loads(applied.stdout)["landed"]
    repository = Repository(checkout, anchor.planning_ref)
    migrated = repository.read_tree(landed)
    aitm_tree = repository.subtree_oid(migrated.tree, ".aitm")

    empty = repository._git("mktree", data=b"").strip()
    extra = b"040000 tree " + empty + b"\tundeclared\0"
    altered = repository._git(
        "mktree", "-z", data=repository._git("ls-tree", "-z", aitm_tree) + extra
    ).strip()
    altered_root = (
        repository._git("mktree", "-z", data=b"040000 tree " + altered + b"\t.aitm\0")
        .decode()
        .strip()
    )
    forged = (
        repository.write_commit_with_parent(
            altered_root, tip, "Add an undeclared empty subtree"
        )
        .decode()
        .strip()
    )

    assert altered_root != migrated.tree
    assert repository.read_tree_entries(altered_root) == repository.read_tree_entries(
        migrated.tree
    )
    report = validate_history(anchor, forged, repository=repository)
    assert report.outcome is LocalOutcome.INTEGRITY_ERROR
    assert report.first_invalid == forged
    assert git(checkout, "rev-parse", anchor.planning_ref) == landed


def test_shared_cutover_recovers_one_result_across_clones(tmp_path: Path) -> None:
    first = tmp_path / "first"
    tip, anchor = declared_fixture(first)
    remote = tmp_path / "host.git"
    git(tmp_path, "init", "--bare", str(remote))
    git(first, "remote", "add", "origin", str(remote))
    config = first / ".aitm.toml"
    config.write_text(
        config.read_text().replace("[store]\n", '[store]\nremote = "origin"\n')
    )
    commit(first, "Use the fixture planning remote")
    git(first, "push", "origin", "trunk", "planning")
    second = tmp_path / "second"
    git(tmp_path, "clone", "--no-local", "-b", "trunk", str(remote), str(second))
    git(second, "branch", "planning", "origin/planning")
    git(second, "config", "user.name", "Competing clone")
    git(second, "config", "user.email", "competitor@example.invalid")

    first_run = migrate(first, "--apply", "--expected-tip", tip)
    assert first_run.returncode == 0, first_run.stderr
    result = json.loads(first_run.stdout)
    assert git(remote, "rev-parse", anchor.planning_ref) == result["landed"]

    second_run = migrate(second, "--apply", "--expected-tip", tip)
    assert second_run.returncode == 0, second_run.stderr
    assert json.loads(second_run.stdout)["landed"] == result["landed"]
    assert git(second, "rev-parse", anchor.planning_ref) == result["landed"]

    # A third clone still has the legacy tip when ordinary code and planning
    # advance independently beyond the completed cutover.
    third = tmp_path / "third"
    git(tmp_path, "clone", "--no-local", "-b", "trunk", str(remote), str(third))
    git(third, "branch", "planning", tip)
    repository = Repository(first, anchor.planning_ref)
    migrated = repository.read_tree(result["landed"])
    newer = repository.create_commit(
        migrated, {".aitm/README.md": b"# Current planning instructions\n"}, "v1 edit"
    )
    git(first, "update-ref", anchor.planning_ref, newer.revision, migrated.revision)
    (first / "code-note.md").write_text("# Independent code change\n")
    commit(first, "Advance code without changing adoption authority")
    git(first, "push", "origin", "trunk", "planning")
    git(third, "fetch", "origin", "trunk")
    git(third, "merge", "--ff-only", "origin/trunk")

    continued = migrate(third, "--apply", "--expected-tip", tip)
    assert continued.returncode == 0, continued.stderr
    assert json.loads(continued.stdout)["landed"] == result["landed"]
    assert git(third, "rev-parse", anchor.planning_ref) == newer.revision
    assert git(remote, "rev-parse", anchor.planning_ref) == newer.revision
    assert not git(third, "for-each-ref", "refs/aitm/candidates")

    git(second, "fetch", "origin", "trunk")
    git(second, "merge", "--ff-only", "origin/trunk")
    recovered = migrate(second, "--apply", "--expected-tip", tip)
    assert recovered.returncode == 0, recovered.stderr
    assert json.loads(recovered.stdout)["landed"] == result["landed"]
    assert git(second, "rev-parse", anchor.planning_ref) == result["landed"]
    assert git(remote, "rev-parse", anchor.planning_ref) == newer.revision
    assert not git(second, "for-each-ref", "refs/aitm/candidates")


@pytest.mark.parametrize("committed", (False, True))
def test_cutover_rechecks_an_ambiguous_transaction(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, committed: bool
) -> None:
    checkout = tmp_path / "ambiguous"
    tip, anchor = declared_fixture(checkout)
    repository = Repository(checkout, anchor.planning_ref)
    transaction = GitRefAdapter.apply_transaction

    def uncertain(adapter, updates, *, verifications=()):
        if committed:
            transaction(adapter, updates, verifications=verifications)
        raise GitCommandError("update-ref", b"fixture interruption")

    monkeypatch.setattr(GitRefAdapter, "apply_transaction", uncertain)
    if not committed:
        with pytest.raises(GitCommandError):
            apply_installed_cutover(repository, tip, anchor.code_default_ref)
        assert git(checkout, "rev-parse", anchor.planning_ref) == tip
        return
    result = apply_installed_cutover(repository, tip, anchor.code_default_ref)
    assert result.replayed
    assert git(checkout, "rev-parse", anchor.planning_ref) == result.landed


def test_apply_validates_with_the_admitted_code_pin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = tmp_path / "installed"
    tip, anchor = declared_fixture(checkout)
    repository = Repository(checkout, anchor.planning_ref)
    installation = Installation(
        repository,
        anchor,
        "example/code",
        "example/planning",
        BacklogIssuer(
            backlog="local",
            backlog_repository="example/planning",
            numbering_namespace="fixture-ids",
        ),
        "adoption fixture",
        code_remote="origin",
        code_remote_ref=anchor.code_default_ref,
    )
    current = git(checkout, "rev-parse", "HEAD")
    stale = git(checkout, "rev-parse", "HEAD^")
    git(checkout, "switch", "--detach")
    assert installation.validated_code_ref is not None
    git(checkout, "update-ref", installation.validated_code_ref, current)
    git(checkout, "update-ref", anchor.code_default_ref, stale, current)
    monkeypatch.setattr(migration, "adoption_installation", lambda _: installation)
    result = apply_installed_cutover(repository, tip, anchor.code_default_ref)
    assert git(checkout, "rev-parse", anchor.planning_ref) == result.landed
    assert git(checkout, "rev-parse", anchor.code_default_ref) == stale
