"""Exercise installed local C26, branchless pickup, Test and #1084 Review."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from shutil import copyfile
from subprocess import run
from sys import executable

import pytest

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding
from aitm_core.models.deliverable_validation import (
    DeliverableValidationCheck,
    DeliverableValidationReceipt,
)
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.evidence import DeliverableValidated
from aitm_core.models.lifecycle import Deliverable
from aitm_core.models.operations import story_event_path
from aitm_core.models.verification import (
    DeliverableCapturePin,
    DeliverableVerificationSubject,
)
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import (
    ReviewAuthority,
    ReviewUnavailable,
    resolve_effective_deliverable_review,
)
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.installation import Installation
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
)
from aitm_core.verification.run import (
    DeliverableExecutionRequest,
    prepare_deliverable_verification,
    run_deliverable_verification,
)
from tests.integration.test_c08 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_deliverable_verification import NATIVE
from tests.integration.test_spike_source_review import (
    ARCHIVE,
    AUTHORS,
    PROFILE_WITH_TEST,
    review_files,
)
from tests.support.c07 import installation as setup_installation
from tests.support.c07 import settings_at
from tests.support.c26 import _review
from tests.support.findings import PROTOTYPE_DIGEST, findings

ATTEMPT = "native-archive-spike"

EXECUTABLE = Path(executable).with_name("aitm")
AUTHOR = AUTHORS[0]


@dataclass(frozen=True)
class LocalReviewFixture:
    root: Path
    story: int
    artifact: str
    retro: str
    holder: Binding
    review_id: str
    archive: str
    moved: str
    changed: str
    code: str
    activation_event: str
    managed_receipt: Path | None
    validation: DeliverableValidationReceipt
    installation: Installation


def cli(root, evidence, label, *args, outcome="completed"):
    p = run(
        [EXECUTABLE, "--json", *map(str, args)],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    answer = loads(p.stdout)
    (evidence / f"{label}.json").write_text(
        dumps(
            {
                "args": args,
                "returncode": p.returncode,
                "result": answer,
                "stderr": p.stderr,
            },
            default=str,
            indent=2,
        )
    )
    assert answer["local"] == outcome and answer["publication"] == "not-applicable", (
        label,
        answer,
        p.stderr,
    )
    print(f"{label}: completed/not-applicable", flush=True)
    return answer


def coordinates(lease):
    return (
        "--binding",
        lease.identity,
        "--generation",
        lease.generation,
        "--session",
        lease.session,
    )


def build_fixture(scratch, *, managed=False):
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
    digest = sha256(report).hexdigest()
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

    # C45 producer stand-ins are the only seeded lifecycle evidence.
    snapshot, developed, raw = state()
    assert developed.domains["lifecycle"].workflow_state.state_id == "dev"
    active = current_attempt(developed)
    assert active.clock_mode == "active" and active.binding == holder.identity
    worktree_artifact = root / artifact_path
    worktree_artifact.parent.mkdir(parents=True, exist_ok=True)
    worktree_artifact.write_bytes(report)
    registration = "c45-registration"
    added = _append(
        EventContext(registration, OWNER, STAMP, policy.source.digest),
        developed,
        raw,
        [
            (
                "core.deliverable.added",
                Deliverable(
                    prototype_sha256=PROTOTYPE_DIGEST,
                    deliverable_id="research",
                    path=artifact_path,
                    raw_digest=digest,
                    canonical_digest=digest,
                    attempt=ATTEMPT,
                    source_snapshot=code,
                ),
                "register",
            )
        ],
    )
    registered = raw + b"\n".join(added.records) + b"\n"
    registered_commit = repo.create_commit(
        snapshot,
        {
            event_path: registered,
            artifact_path: report,
        },
        "Seed only C45 registration and the original research artifact",
    )
    assert repo.compare_and_swap(registered_commit.revision, snapshot.revision)
    checks = ()
    managed_receipt = None
    if managed:
        request = DeliverableExecutionRequest(
            subject=DeliverableVerificationSubject(
                story=story,
                attempt=ATTEMPT,
                binding=holder.identity,
                generation=holder.generation,
                source=holder.source,
                pin=DeliverableCapturePin(
                    deliverable_id="research",
                    path=artifact_path,
                    raw_digest=digest,
                    plan_digest=accepted.canonical_digest,
                ),
                check_id="verify-report",
                command=check,
            ),
            session=holder.session,
        )
        prepared = prepare_deliverable_verification(installation, request)
        assert prepared.local == "completed", prepared
        execution = run_deliverable_verification(installation, request)
        assert execution.command.local == "completed" and execution.proof, execution
        checks = (
            DeliverableValidationCheck(check_id="verify-report", proof=execution.proof),
        )
        _, developed, _ = state()
        (execution_id,) = current_attempt(developed).executions
        managed_receipt = (
            state_directory(repo)
            / "verification"
            / "runs"
            / execution_id
            / "receipt.json"
        )
        assert managed_receipt.is_file()

    receipt = DeliverableValidationReceipt(
        story=story,
        attempt=ATTEMPT,
        generation=holder.generation,
        binding=holder.identity,
        policy_digest=policy.source.digest,
        plan_digest=accepted.canonical_digest,
        registration_event_id=f"{registration}:register:{story}",
        deliverable_id="research",
        research_snapshot=holder.source,
        path=artifact_path,
        raw_digest=digest,
        canonical_digest=digest,
        format_kind="utf8-text",
        format_result="pass",
        checks=checks,
    )

    snapshot, developed, registered = state()
    checked_batch = _append(
        EventContext("c45-validate", OWNER, STAMP, policy.source.digest),
        developed,
        registered,
        [
            (
                "core.deliverable.validated",
                DeliverableValidated(
                    attempt=ATTEMPT,
                    generation=holder.generation,
                    deliverable_id="research",
                    deliverable_digest=digest,
                    input_baseline=code,
                    check_policy=policy.source.digest,
                    result="pass",
                    proof_refs=tuple(item.proof for item in checks)
                    or ("format:utf8-text",),
                    validation_receipt=receipt.reference,
                ),
                "validate",
            )
        ],
    )
    retained = registered + b"\n".join(checked_batch.records) + b"\n"
    seeded = repo.create_commit(
        snapshot,
        {
            event_path: retained,
            receipt.reference.path: receipt.content,
        },
        "Seed only the C45 typed validation summary and receipt",
    )
    assert repo.compare_and_swap(seeded.revision, snapshot.revision)

    cli(root, evidence, "11-test-entry", "promote", story, *scoped, "--target", "test")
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
    assert (
        guard.payload.deliverable.validation_event_id
        == f"c45-validate:validate:{story}"
    )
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
    moved = repo.create_commit(
        archive,
        {artifact_path: report},
        "Retain same bytes in a different archive commit",
    )
    changed = repo.create_commit(
        archive, {artifact_path: report + b"Wrong bytes\n"}, "Changed archive bytes"
    )
    assert archive.revision != moved.revision and archive.tree == moved.tree
    assert repo.has_regular_blob(archive.tree, artifact_path)
    assert repo.read_blobs(archive.tree, (artifact_path,))[artifact_path] == report
    assert git(root, "rev-parse", "HEAD") == git(root, "rev-parse", DEFAULT) == code
    git(root, "update-ref", "-d", ARCHIVE, code)
    assert git(root, "for-each-ref", "--format=%(refname)", ARCHIVE) == ""
    retrospective = root / retro_path
    retrospective.parent.mkdir(parents=True, exist_ok=True)
    retrospective.write_bytes(
        b"# Archive closeout\n\nThe archived artifact preserves the reviewed research bytes.\n"
    )
    return LocalReviewFixture(
        root,
        story,
        artifact_path,
        retro_path,
        holder,
        review_id,
        archive.revision,
        moved.revision,
        changed.revision,
        code,
        witness.activation_event,
        managed_receipt,
        receipt,
        installation,
    )


def retain_competing_validation(repo, fixture, **wrong):
    good = fixture.validation
    rejected = good.model_copy(update=wrong)
    snapshot = repo.tip()
    path = story_event_path(fixture.story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    rows = _append(
        EventContext("competing-validation", OWNER, STAMP, good.policy_digest),
        state,
        raw,
        [
            (
                "core.deliverable.validated",
                DeliverableValidated(
                    attempt=good.attempt,
                    generation=good.generation,
                    deliverable_id=good.deliverable_id,
                    deliverable_digest=good.canonical_digest,
                    input_baseline=good.research_snapshot.commit,
                    check_policy=good.policy_digest,
                    result="pass",
                    proof_refs=("format:utf8-text",),
                    validation_receipt=rejected.reference,
                ),
                "validate",
            )
        ],
    )
    assert (
        decode_deliverable_validation_receipt(
            fixture.story, rejected.reference, rejected.content
        )
        == rejected
    )
    competing = repo.create_commit(
        snapshot,
        {
            path: raw + b"\n".join(rows.records) + b"\n",
            rejected.reference.path: rejected.content,
        },
        "Retain a canonical C45 summary with conflicting proof identity",
    )
    assert repo.compare_and_swap(competing.revision, snapshot.revision)
    return competing


@pytest.mark.parametrize("managed", [False, True], ids=["format-only", "managed"])
def test_installed_local_spike_archive_close_and_replay(tmp_path, managed):
    fixture = build_fixture(tmp_path, managed=managed)
    root = fixture.root
    repo = Repository(root, PLANNING)
    evidence = tmp_path / "evidence"
    scoped = ("--story", fixture.story, *coordinates(fixture.holder))
    delivery = (
        "deliver",
        *scoped,
        "--review",
        fixture.review_id,
        "--method",
        "archive",
    )
    closing = ("signoff", *scoped, "--retro", fixture.retro, "--confidence", 4)
    before = repo.tip()
    cli(root, evidence, "14-archive-missing", *delivery, outcome="unavailable")
    assert repo.tip() == before
    git(root, "update-ref", ARCHIVE, fixture.changed)
    cli(root, evidence, "14b-wrong-bytes", *delivery, outcome="refused")
    assert repo.tip() == before
    git(root, "update-ref", ARCHIVE, fixture.archive, fixture.changed)
    if not managed:
        auth = ReviewAuthority(
            Workspace(fixture.installation),
            fixture.story,
            fixture.holder.identity,
            fixture.holder.generation,
            fixture.holder.session,
        )
        for label, wrong in (
            ("wrong-generation", {"generation": fixture.holder.generation + 1}),
            ("wrong-raw-digest", {"raw_digest": "d" * 64}),
        ):
            competing = retain_competing_validation(repo, fixture, **wrong)
            with pytest.raises(
                ReviewUnavailable, match="does not bind the exact attempt and artifact"
            ):
                resolve_effective_deliverable_review(auth, fixture.review_id)
            cli(root, evidence, f"14d-{label}", *delivery, outcome="unavailable")
            assert repo.tip() == competing
            assert repo.compare_and_swap(before.revision, competing.revision)
        cli(
            root,
            evidence,
            "14e-rework-from-first-review",
            "demote",
            fixture.story,
            *coordinates(fixture.holder),
            "--target",
            "dev",
            "--reason",
            "Inspect another research pass",
        )
        for dest in ("test", "review"):
            cli(
                root,
                evidence,
                f"14e-reenter-{dest}",
                "promote",
                fixture.story,
                *coordinates(fixture.holder),
                "--target",
                dest,
            )
        entered = repo.tip()
        cli(root, evidence, "14f-older-review-refused", *delivery, outcome="refused")
        assert repo.tip() == entered
        review_root = tmp_path / "artifact-review"
        record_path = review_root / "record.json"
        review_record = loads(record_path.read_bytes())
        credentials = f"{fixture.review_id}-new-entry"
        review_record["record_id"] = credentials
        response = (
            b"Independent review after re-entry confirms the exact immutable results."
        )
        (review_root / "response.md").write_bytes(response)
        review_record["responses"][0]["digest"] = sha256(response).hexdigest()
        record_path.write_text(dumps(review_record))
        cli(
            root,
            evidence,
            "14g-new-effective-review",
            "review",
            "pass",
            *scoped,
            "--evidence",
            record_path,
            "--identity-map",
            review_root / "identities.json",
        )
        assert (
            resolve_effective_deliverable_review(auth, credentials).activation_event
            != fixture.activation_event
        )
        delivery = ("deliver", *scoped, "--review", credentials, "--method", "archive")
    if fixture.managed_receipt is not None:
        receipt = fixture.managed_receipt.read_bytes()
        fixture.managed_receipt.unlink()
        cli(
            root,
            evidence,
            "14c-managed-proof-missing",
            *delivery,
            outcome="unavailable",
        )
        assert repo.tip() == before
        fixture.managed_receipt.write_bytes(receipt)
    original = cli(root, evidence, "15-deliver", *delivery)
    observed = repo.tip()
    repeated = cli(root, evidence, "16-deliver-repeat", *delivery)
    assert repeated["operation_id"] == original["operation_id"]
    assert repo.tip() == observed
    assert git(root, "rev-parse", ARCHIVE) == fixture.archive

    git(root, "update-ref", ARCHIVE, fixture.moved, fixture.archive)
    cli(root, evidence, "17-stale-archive-signoff", *closing, outcome="unavailable")
    assert repo.tip() == observed
    git(root, "update-ref", ARCHIVE, fixture.archive, fixture.moved)
    if fixture.managed_receipt is not None:
        fixture.managed_receipt.unlink()
        cli(
            root,
            evidence,
            "17b-managed-close-proof-missing",
            *closing,
            outcome="unavailable",
        )
        assert repo.tip() == observed
        fixture.managed_receipt.write_bytes(receipt)
    if not managed:
        competing = retain_competing_validation(repo, fixture, raw_digest="d" * 64)
        cli(
            root,
            evidence,
            "17c-competing-close-validation",
            *closing,
            outcome="unavailable",
        )
        assert repo.tip() == competing
        assert repo.compare_and_swap(observed.revision, competing.revision)
    closed = cli(root, evidence, "18-authored-signoff", *closing)
    terminal = repo.tip()
    event_path = story_event_path(fixture.story)
    raw = repo.read_blobs(terminal.tree, (event_path,))[event_path]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.terminal
    assert state.domains["lifecycle"].signoff.verdict == "delivered"
    assert current_attempt(state).closed
    (row,) = state.domains["evidence"].facts["core.delivery.verified"]
    assert row.envelope.operation_id == original["operation_id"]
    assert f"archive-commit:{fixture.archive}" in row.payload.proof_refs
    assert (
        repo.read_blobs(terminal.tree, (fixture.retro,))[fixture.retro]
        == (root / fixture.retro).read_bytes()
    )

    git(root, "update-ref", ARCHIVE, fixture.moved, fixture.archive)
    (root / fixture.artifact).unlink()
    replay = cli(root, evidence, "19-historical-signoff", *closing)
    assert replay["operation_id"] == closed["operation_id"]
    assert repo.tip() == terminal
    assert git(root, "rev-parse", ARCHIVE) == fixture.moved
    assert (
        git(root, "rev-parse", "HEAD")
        == git(root, "rev-parse", DEFAULT)
        == fixture.code
    )
