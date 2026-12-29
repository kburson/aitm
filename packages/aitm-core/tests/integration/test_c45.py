"""C45 native lifecycle using the artifact produced by the installed CLI."""

from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from shutil import copyfile
from subprocess import check_output
from sys import executable

import pytest

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.operations import story_event_path
from aitm_core.reviews.activation import (
    ReviewAuthority,
    resolve_effective_deliverable_review,
)
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.bundle_filesystem import BUNDLE_FILESYSTEM
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
)
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c08 import (
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_deliverable_verification import NATIVE
from tests.integration.test_spike_archive_closeout import cli, coordinates
from tests.integration.test_spike_source_review import (
    ARCHIVE,
    AUTHORS,
    PROFILE_WITH_TEST,
    review_files,
)
from tests.support.c07 import installation as setup_installation
from tests.support.c07 import settings_at
from tests.support.c26 import _review
from tests.support.findings import PROTOTYPE, findings

ATTEMPT = "native-archive-spike"
EXECUTABLE = Path(executable).with_name("aitm")
AUTHOR = AUTHORS[0]


def _atomic_parent(root, repo, snapshot, event_path, path, identity):
    revision = git(root, "log", "-1", "--format=%H", snapshot.revision, "--", path)
    introduced = repo.read_tree(revision)
    parent = repo.read_tree(git(root, "rev-parse", f"{revision}^"))
    old = repo.read_blobs(parent.tree, (path, event_path))
    new = repo.read_blobs(introduced.tree, (path, event_path))
    assert old[path] is None and new[path] is not None
    assert identity not in {loads(line)["id"] for line in old[event_path].splitlines()}
    assert identity in {loads(line)["id"] for line in new[event_path].splitlines()}


def _walk(scratch, *, managed=False, failed=False):
    evidence = scratch / "evidence"
    evidence.mkdir()
    root = scratch / "local"
    root.mkdir()
    git(root, "init", "-q", "-b", "trunk")
    identify(root)
    genesis = empty_planning_root(root)
    git(root, "update-ref", PLANNING, genesis)
    commit_file(root, ".aitm.toml", settings_at(genesis).encode())
    if managed:
        config = root / ".aitm.toml"
        commit_file(
            root,
            ".aitm.toml",
            config.read_bytes().replace(
                b'prepare_network = "deny"', b'prepare_network = "allow"'
            ),
        )
        for filename in ("pyproject.toml", "uv.lock", "check_spike.py"):
            copyfile(NATIVE / filename, root / filename)
        git(root, "add", "pyproject.toml", "uv.lock", "check_spike.py")
        git(root, "commit", "-qm", "Pin the declared native verification environment")
    code = commit_file(root, WORKFLOW, PROFILE_WITH_TEST)
    repo = Repository(root, PLANNING)
    installation = setup_installation(repo, genesis)
    checked = preflight_policy(installation)
    policy = checked.policy
    assert policy is not None and policy.revision == code
    assert checked.views.code_freshness == "local-only"
    assert not installation.code_remote and not installation.store.planning_remote
    assert not git(root, "remote")
    state_directory(repo).mkdir(parents=True, exist_ok=True)
    _record_installation(installation, code)
    descriptor = state_directory(repo) / "installation.json"
    anchor = scratch / "anchor.json"
    anchor.write_text(dumps(loads(descriptor.read_bytes())["anchor"]))
    tree = repo.read_tree(code).tree

    draft = cli(
        root,
        evidence,
        "01-create-draft",
        "draft",
        "new",
        "Spike archival publication proof",
        "--anchor",
        anchor,
        "--installation",
        descriptor,
    )
    git(root, "update-ref", ARCHIVE, code)
    allocated = cli(
        root,
        evidence,
        "02-graduate-spike",
        "graduate",
        "--draft",
        draft["entity"]["identity"],
        "--kind",
        "spike",
        "--target",
        ARCHIVE,
    )
    story = allocated["issue"]
    event_path = story_event_path(story)
    folder = str(Path(event_path).parent)
    plan_path = f"{folder}/plan/current.md"
    artifact_path = f"{folder}/attachments/research.txt"
    retro_path = f"{folder}/retro/close.md"

    def state():
        snapshot = repo.tip()
        raw = repo.read_blobs(snapshot.tree, (event_path,))[event_path]
        return snapshot, fold(raw.splitlines(keepends=True), core_reducers()), raw

    _, opened, _ = state()
    life = opened.domains["lifecycle"]
    assert life.kind == "spike" and life.graduation.delivery_target.ref == ARCHIVE
    assert life.graduation.delivery_target.repository == installation.code_repository
    from tests.integration.test_provisional_plan import accept_fixture_design

    design_id = accept_fixture_design(
        scratch,
        root,
        repo,
        story,
        "Verify the archived report retains the exact validated bytes.",
    )
    planning = cli(
        root,
        evidence,
        "03-planner-bind",
        "bind",
        story,
        "--session",
        "planner",
        "--path",
        plan_path,
    )
    planner = Binding.model_validate_json(planning["evidence"][0])
    if life.workflow_state.state_id != "plan":
        cli(
            root,
            evidence,
            "04-enter-plan",
            "promote",
            story,
            *coordinates(planner),
            "--target",
            "plan",
        )
    assert state()[1].domains["lifecycle"].workflow_state.state_id == "plan"

    report = findings(code)
    digest = "0" * 64 if failed else sha256(report).hexdigest()
    check = f"uv run python check_spike.py {artifact_path} {digest}"
    plan_header = {
        "schema": "aitm.doc/v1",
        "story": story,
        "role": "plan",
        "source": f"deliverable:{code}:{tree}",
        "deliverable-format": {
            "schema": "aitm.deliverable-format/v1",
            "kind": "utf8-text",
        },
        "deliverable-checks": {
            "schema": "aitm.deliverable-checks/v1",
            "checks": [{"check_id": "verify-report", "command": check}]
            if managed
            else [],
        },
    }
    plan = b"---\n" + dumps(plan_header).encode() + b"\n---\n# Spike research plan\n"
    plan_target = root / plan_path
    plan_target.parent.mkdir(parents=True, exist_ok=True)
    plan_target.write_bytes(plan)
    cli(
        root,
        evidence,
        "05-sync-authored-plan",
        "sync",
        story,
        *coordinates(planner),
        "--path",
        plan_path,
    )
    plan_digest = canonicalize(plan, DocumentSchema())
    bundle = scratch / "plan-review"
    _review(bundle, plan_path, "sar", plan, plan)
    for document in bundle.glob("*.md"):
        raw = document.read_bytes()
        document.write_bytes(
            raw.replace(b"story: 16\n", f"story: {story}\n".encode(), 1)
        )
    identity_map = scratch / "plan-identities.json"
    identity_map.write_text(
        dumps(
            {
                "evidence": "C26 declared-manual fixture identity",
                "bindings": [
                    {
                        "participant": {
                            "namespace": "recorded-session",
                            "session": "fixture",
                            "provider": "fixture",
                        },
                        "session_id": "fixture",
                        "provider_family": "fixture",
                    }
                ],
            }
        )
    )
    review_args = (
        "--story",
        story,
        "--doc",
        plan_path,
        *coordinates(planner),
        "--identity-map",
        identity_map,
    )
    cli(
        root,
        evidence,
        "06-import-c26-plan-review",
        "review",
        "import",
        bundle,
        *review_args,
        "--expected-base",
        plan_digest.raw_sha256,
    )
    (review_record,) = [
        key
        for key in state()[1].domains["evidence"].document_reviews
        if key != design_id
    ]
    cli(
        root,
        evidence,
        "07-accept-c26-plan",
        "plan",
        "accept",
        *review_args,
        "--review",
        review_record,
    )
    accepted = state()[1].domains["lifecycle"].accepted_documents["plan"]
    assert accepted.canonical_digest == plan_digest.canonical_sha256
    assert (
        accepted.raw_digest == plan_digest.raw_sha256 and len(accepted.review_refs) == 2
    )

    bound = cli(
        root,
        evidence,
        "08-branchless-bind",
        "bind",
        story,
        "--deliverable",
        "--session",
        AUTHOR.session,
        "--session-namespace",
        AUTHOR.namespace,
        "--session-provider",
        AUTHOR.provider,
        "--attempt",
        ATTEMPT,
        "--commit",
        code,
        "--tree",
        tree,
        "--path",
        plan_path,
        "--path",
        artifact_path,
        "--recover",
        planner.identity,
        "--generation",
        planner.generation,
    )
    holder = Binding.model_validate_json(bound["evidence"][0])
    assert holder.branch is None and holder.generation == planner.generation + 1
    scoped = coordinates(holder)
    cli(
        root,
        evidence,
        "09-accepted-jit",
        "jit",
        "--story",
        story,
        *scoped,
        "--attempt",
        ATTEMPT,
        "--attempt-generation",
        holder.generation,
        "--baseline",
        code,
        "--coverage",
        plan_path,
    )
    cli(root, evidence, "10-develop", "promote", story, *scoped, "--target", "dev")

    before, developed, _ = state()
    assert current_attempt(developed).clock_mode == "active"
    worktree_artifact = root / artifact_path
    worktree_artifact.parent.mkdir(parents=True, exist_ok=True)
    if not managed:
        explained = cli(
            root,
            evidence,
            "10b-explain-registration-missing",
            "explain",
            story,
            "--anchor",
            anchor,
            "--installation",
            descriptor,
        )
        (guard,) = explained["read"]["transition"]["guards"]
        assert guard["guard"] == "core.dev.deliverable-registered"
        assert guard["status"] != "pass"
        cli(
            root,
            evidence,
            "10c-refuse-test-before-registration",
            "promote",
            story,
            *scoped,
            "--target",
            "test",
            outcome="refused",
        )
        assert state()[1].domains["lifecycle"].workflow_state.state_id == "dev"
        before = repo.tip()
    worktree_artifact.write_bytes(report)
    add = ("deliverable", "add", "--story", story, *scoped, "--path", artifact_path)
    validate = ("deliverable", "validate", "--story", story, *scoped)
    prototype = root / f".aitm-prototype-{story}"
    prototype.mkdir()
    (prototype / "prototype").write_bytes(PROTOTYPE)
    output = check_output([executable, str(prototype / "prototype")], text=True)
    assert output.strip() == loads(report)["observations"]
    worktree_artifact.write_bytes(b"arbitrary bytes")
    cli(root, evidence, "reject-unstructured", *add, outcome="refused")
    assert repo.tip() == before
    worktree_artifact.write_bytes(report)
    cli(root, evidence, "11-register", *add)
    registered, projection, _ = state()
    (registration,) = projection.domains["lifecycle"].deliverables.values()
    (registration_id,) = projection.domains["evidence"].deliverable_registration_events[
        registration.deliverable_id
    ]
    assert repo.read_blobs(registered.tree, (artifact_path,))[artifact_path] == report
    assert repo.read_blobs(before.tree, (artifact_path,))[artifact_path] is None
    _atomic_parent(root, repo, registered, event_path, artifact_path, registration_id)
    if managed:
        BUNDLE_FILESYSTEM.discard(prototype)
    cli(root, evidence, "12-replay-registration", *add)
    assert repo.tip() == registered
    if not managed:
        cli(
            root,
            evidence,
            "12b-sync-identical",
            "sync",
            story,
            *scoped,
            "--path",
            artifact_path,
        )
        pinned = Workspace(installation).require(
            holder.scope, holder.identity, holder.generation, holder.session
        )
        assert (
            next(path for path in pinned.paths if path.path == artifact_path).digest
            == registration.raw_digest
        )
        worktree_artifact.write_bytes(report + b"changed")
        blocked = cli(
            root,
            evidence,
            "12c-refuse-synced-replacement",
            "sync",
            story,
            *scoped,
            "--path",
            artifact_path,
            outcome="refused",
        )
        assert "deliverable-registration-immutable" in blocked["evidence"]
        worktree_artifact.unlink()
        cli(
            root,
            evidence,
            "12d-refuse-synced-delete",
            "sync",
            story,
            *scoped,
            "--delete",
            artifact_path,
            outcome="refused",
        )
        assert repo.tip() == registered
        worktree_artifact.write_bytes(report)
        explained = cli(
            root,
            evidence,
            "12e-explain-registration",
            "explain",
            story,
            "--anchor",
            anchor,
            "--installation",
            descriptor,
        )
        (guard,) = explained["read"]["transition"]["guards"]
        assert (guard["guard"], guard["status"]) == (
            "core.dev.deliverable-registered",
            "pass",
        )
        assert repo.tip() == registered
    cli(root, evidence, "13-test-entry", "promote", story, *scoped, "--target", "test")
    assert not state()[1].domains["evidence"].facts.get("core.deliverable.validated")
    if not managed:
        prior = repo.tip()
        cli(root, evidence, "reject-leftovers", *validate, outcome="refused")
        assert repo.tip() == prior
        BUNDLE_FILESYSTEM.discard(prototype)
    assert not prototype.exists()

    validation = cli(
        root,
        evidence,
        "14-validate",
        *validate,
        outcome="refused" if failed else "completed",
    )
    snapshot, validated, retained = state()
    events = validated.domains["evidence"].facts
    if failed:
        assert not events.get("core.deliverable.validated")
        assert not events.get("core.deliverable.check-effective")
        assert validated.domains["lifecycle"].workflow_state.state_id == "test"
        (execution,) = current_attempt(validated).executions.values()
        assert execution[-1].phase == "finished" and execution[-1].outcome == "failed"
        (locator,) = [
            loads(line)["receipt"]
            for line in validation["evidence"]
            if line.startswith('{"receipt":')
        ]
        diagnostic = VerificationReceipt.model_validate_json(Path(locator).read_bytes())
        assert diagnostic.proof == execution[-1].proof
        assert diagnostic.result == "failed" and diagnostic.exit_code == 7
        assert current_attempt(validated).clock_mode == "active"
        assert "deliverable-validation/" not in git(
            root, "ls-tree", "-r", "--name-only", snapshot.revision
        )
        cli(root, evidence, "15-failed-replay", *validate, outcome="refused")
        assert repo.tip() == snapshot
        cli(
            root,
            evidence,
            "16-review-refused",
            "promote",
            story,
            *scoped,
            "--target",
            "review",
            outcome="refused",
        )
        assert state()[1].domains["lifecycle"].workflow_state.state_id == "test"
        return
    (summary,) = events["core.deliverable.validated"]
    reference = summary.payload.validation_receipt
    content = repo.read_blobs(snapshot.tree, (reference.path,))[reference.path]
    receipt = decode_deliverable_validation_receipt(story, reference, content)
    _atomic_parent(
        root, repo, snapshot, event_path, reference.path, summary.envelope.id
    )
    assert receipt.registration_event_id == registration_id
    assert bool(receipt.checks) is managed
    cli(root, evidence, "15-replay-validation", *validate)
    assert repo.tip() == snapshot
    cli(
        root,
        evidence,
        "12-review-entry",
        "promote",
        story,
        *scoped,
        "--target",
        "review",
    )
    _, review_entry, _ = state()
    assert review_entry.domains["lifecycle"].workflow_state.state_id == "review"
    guard = review_entry.domains["evidence"].deliverable_review_entry
    assert guard is not None
    assert guard.payload.deliverable.validation_event_id == summary.envelope.id
    assert current_attempt(review_entry).clock_mode == "active"
    assert not review_entry.domains["evidence"].reviews

    reviewer_folder = scratch / "artifact-review"
    review_options = review_files(reviewer_folder, holder, report, (AUTHOR,))
    reviewer_record = reviewer_folder / "record.json"
    record = loads(reviewer_record.read_bytes())
    record.update(story=story, attempt=ATTEMPT)
    record["source"]["path"] = artifact_path
    reviewer_record.write_text(dumps(record))
    review_id = record["record_id"]
    cli(
        root,
        evidence,
        "13-independent-source-review",
        "review",
        "pass",
        "--story",
        story,
        *scoped,
        *review_options,
    )
    _, reviewed, review_raw = state()
    assert current_attempt(reviewed).clock_mode == "review-stopped"
    assert bool(current_attempt(reviewed).executions) is managed
    held = reviewed.domains["evidence"]
    assert list(held.reviews) == list(held.effective_reviews) == [review_id]
    witness = resolve_effective_deliverable_review(
        ReviewAuthority(
            Workspace(installation),
            story,
            holder.identity,
            holder.generation,
            holder.session,
        ),
        review_id,
    )
    assert witness.qualification.source.scope == ARCHIVE
    assert witness.qualification.source.path == artifact_path
    assert witness.qualification.validation_receipt == receipt.reference
    receipt_bytes = repo.read_blobs(repo.tip().tree, (receipt.reference.path,))[
        receipt.reference.path
    ]
    assert (
        decode_deliverable_validation_receipt(story, receipt.reference, receipt_bytes)
        == receipt
    )
    (evidence / "review-events.jsonl").write_bytes(review_raw)

    base = repo.read_tree(code)
    archive = repo.create_commit(
        base, {artifact_path: report}, "Publish exact research artifact"
    )
    assert repo.read_blobs(archive.tree, (artifact_path,))[artifact_path] == report
    assert git(root, "rev-parse", "HEAD") == code
    git(root, "update-ref", ARCHIVE, archive.revision, code)
    delivery = (
        "deliver",
        "--story",
        story,
        *scoped,
        "--review",
        review_id,
        "--method",
        "archive",
    )
    delivered = cli(root, evidence, "17-archive", *delivery)
    authored = root / retro_path
    authored.parent.mkdir(parents=True, exist_ok=True)
    authored.write_text(
        "# Spike retrospective\n\nThe archived bytes match the reviewed research artifact.\n"
    )
    close = (
        "signoff",
        "--story",
        story,
        *scoped,
        "--retro",
        retro_path,
        "--confidence",
        4,
    )
    closed = cli(root, evidence, "18-signoff", *close)
    terminal, completed, _ = state()
    assert completed.domains["lifecycle"].signoff.verdict == "delivered"
    assert current_attempt(completed).closed
    (observed,) = completed.domains["evidence"].facts["core.delivery.verified"]
    assert observed.envelope.operation_id == delivered["operation_id"]
    assert f"archive-commit:{archive.revision}" in observed.payload.proof_refs
    retained = repo.read_blobs(terminal.tree, (artifact_path,))[artifact_path]
    assert sha256(retained).hexdigest() == registration.raw_digest
    result = loads(retained)
    header = dict(
        schema="aitm.doc/v1", role="plan", story=story + 1, title=result["consumer"]
    )
    feature_plan = (
        f"---\n{dumps(header)}\n---\n"
        f"Implement: {result['implications']}\nLimit: {result['limitations']}\n"
        f"Evidence: #{story} {artifact_path}@{registration.raw_digest}\n"
    ).encode()
    plan_identity = canonicalize(feature_plan, DocumentSchema())
    assert plan_identity.raw_sha256 == sha256(feature_plan).hexdigest()
    assert b"Display 7 without wrapping for this pair" in feature_plan
    assert b"One pair only" in feature_plan
    assert not prototype.exists()
    worktree_artifact.unlink()
    replay = cli(root, evidence, "19-cold-signoff", *close)
    assert replay["operation_id"] == closed["operation_id"]
    assert repo.tip() == terminal
    assert git(root, "rev-parse", "HEAD") == code


@pytest.mark.parametrize("managed", [False, True], ids=["format-only", "managed"])
def test_spike_cli_walk(tmp_path, managed):
    _walk(tmp_path, managed=managed)


def test_spike_cli_failed_managed_check(tmp_path):
    _walk(tmp_path, managed=True, failed=True)
