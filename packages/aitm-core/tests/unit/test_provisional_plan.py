"""Qualify only the current installed Plan intake of an advisory provisional attempt."""

from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome, RefObservation, StoreAnchor
from aitm_core.models.operations import PreflightOutcome, story_event_path
from aitm_core.relationships import StoryGraph
from aitm_core.rules import provisional_plan
from aitm_core.rules.trips import current_attempt, preflight_attempt
from aitm_core.store.backend import OperationContext, Snapshot
from aitm_core.store.fetch import Freshness
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.sync import _operation
from aitm_core.store.workspace import BindingConflict
from tests.unit.test_c26_acceptance import policy as policy
from tests.unit.test_c28_transitions import NOW
from tests.unit.test_c28_transitions import context as context

PLAN = ".aitm/stories/000/1/plan/current.md"
DESIGN = ".aitm/stories/000/1/design/current.md"
JOURNAL = story_event_path(1)
PLANNING = "refs/heads/planning"
DEFAULT = "refs/heads/trunk"
SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
CONTENT = (
    "---\nschema: aitm.doc/v1\nstory: 1\nrole: plan\n"
    f"source: source:{SOURCE.commit}:{SOURCE.tree}\n---\nPlan.\n"
).encode()


@pytest.fixture
def intake(context, monkeypatch):
    from aitm_core.machine.transitions import transition

    request = replace(
        context,
        owner=context.owner.model_copy(
            update={
                "actor": context.owner.actor.model_copy(
                    update={"session": "writer", "harness": "aitm-cli"}
                )
            }
        ),
        mode="advisory",
    )
    assert transition(request).command.local == LocalOutcome.COMPLETED
    raw = request.backend.read(request.backend.snapshot(), (JOURNAL,))[JOURNAL]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    assert attempt.started.provisional and attempt.binding is None
    graph = StoryGraph({1: state.domains["lifecycle"]}, {1: state}, {JOURNAL: raw})
    snap = Snapshot("fixture-repo", "c" * 40, "d" * 40)
    anchor = StoreAnchor(
        store_uuid="11111111-1111-4111-8111-111111111111",
        root_commit="e" * 40,
        code_default_ref=DEFAULT,
        planning_ref=PLANNING,
        planning_remote=None,
    )
    lease = Binding(
        identity="b",
        generation=1,
        anchor=anchor,
        scope=StoryRef(story=1),
        purpose="planning",
        session="writer",
        worktree="/working",
        git_directory="/git",
        planning=SourceSnapshot(commit=snap.revision, tree=snap.tree),
        paths=(dict(path=PLAN, digest=None), dict(path=DESIGN, digest=None)),
    )
    refs = {DEFAULT: SOURCE.commit, PLANNING: snap.revision}
    tree = {SOURCE.commit: SOURCE.tree, snap.revision: snap.tree}
    content = {JOURNAL: raw, PLAN: None, DESIGN: None}
    repo = SimpleNamespace(
        ref=PLANNING,
        identity=snap.store,
        tip=lambda: snap,
        commit_tree_oid=tree.__getitem__,
        read_blobs=lambda tree, paths: {path: content.get(path) for path in paths},
    )
    installation = SimpleNamespace(repository=repo, store=anchor, code_remote=None)
    views = SimpleNamespace(
        local=RefObservation(ref=DEFAULT, observed_commit=SOURCE.commit),
        planning=RefObservation(ref=PLANNING, observed_commit=snap.revision),
        code_freshness=Freshness.LOCAL_ONLY,
    )
    policy = SimpleNamespace(
        revision=SOURCE.commit,
        tree=SOURCE.tree,
        writes_fenced=False,
        source=SimpleNamespace(digest=request.policy_digest),
        workflow=SimpleNamespace(digest=request.profile.source.digest),
        config=SimpleNamespace(enforcement=SimpleNamespace(mode="advisory")),
    )
    checked = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED, policy=policy, views=views
    )
    current = SimpleNamespace(lease=lease, bytes=CONTENT)

    def require(scope, identity, generation, session):
        observed = current.lease
        if (
            observed is None
            or (scope, identity, generation, session)
            != (
                observed.scope,
                observed.identity,
                observed.generation,
                observed.session,
            )
            or observed.git_directory != "/git"
        ):
            raise BindingConflict("Held receipt changed.")
        return observed

    workspace = SimpleNamespace(
        repo=repo,
        installation=installation,
        require=require,
        filesystem=SimpleNamespace(read=lambda root, path: current.bytes),
    )
    monkeypatch.setattr(
        provisional_plan, "load_profile", lambda policy: request.profile
    )
    monkeypatch.setattr(
        provisional_plan, "read_enumerated_direct_ref", lambda repo, ref: refs.get(ref)
    )

    def operation(*, writes=None, probe=False):
        reads = (
            {JOURNAL: raw}
            if probe
            else {
                JOURNAL: raw,
                PLAN: content[PLAN],
                **{path: content.get(path) for path in (writes or {})},
            }
        )
        return _operation(
            lease,
            request.policy_digest,
            reads,
            {} if probe else ({PLAN: CONTENT} if writes is None else writes),
            "authored-plan-test",
        )

    def qualify(op, *, path=PLAN, probe=False, proof=None):
        scope = provisional_plan.ProvisionalPlanIntake(
            workspace,
            checked,
            snap,
            request.owner,
            op,
            path,
            sync_probe=probe,
            review=proof,
        )
        ctx = OperationContext(op, snap, (attempt,))
        return preflight_attempt(
            ctx,
            graph,
            None,
            datetime.fromisoformat(NOW),
            "advisory",
            provisional_plan=scope,
        )

    return SimpleNamespace(
        qualify=qualify,
        operation=operation,
        workspace=workspace,
        current=current,
        checked=checked,
        installation=installation,
        refs=refs,
        graph=graph,
        raw=raw,
        repo=repo,
        request=request,
        lease=lease,
        content=content,
        snapshot=snap,
        attempt=attempt,
    )


@pytest.mark.parametrize("probe", (False, True))
def test_exact_single_plan_sync_qualifies_without_declaring_measured_activity(
    intake, probe
):
    result = intake.qualify(intake.operation(probe=probe), probe=probe)
    assert result.preflight.outcome == PreflightOutcome.PASSED
    assert result.preflight.reason == "activity-unknown"
    assert result.cause is None


@pytest.mark.parametrize(
    "case",
    (
        "wrong-selection",
        "empty-write",
        "mixed",
        "delete",
        "changed-content",
        "wrong-generation",
        "wrong-binding",
        "copied-worktree",
        "symbolic-default",
        "symbolic-planning",
        "hosted",
        "shared",
        "moved",
    ),
)
def test_unqualified_provisional_plan_still_holds(intake, monkeypatch, case):
    operation, path, probe = intake.operation(), PLAN, False
    if case == "wrong-selection":
        operation, path, probe = intake.operation(probe=True), DESIGN, True
    elif case == "empty-write":
        operation = intake.operation(writes={})
    elif case == "mixed":
        operation = intake.operation(writes={PLAN: CONTENT, DESIGN: CONTENT})
    elif case == "delete":
        operation = intake.operation(writes={PLAN: None})
    elif case == "changed-content":
        intake.current.bytes = CONTENT + b"later contents"
    elif case in ("wrong-generation", "wrong-binding", "copied-worktree"):
        changed = {
            "wrong-generation": ("generation", 2),
            "wrong-binding": ("identity", "other"),
            "copied-worktree": ("git_directory", "/other"),
        }[case]
        intake.current.lease = intake.lease.model_copy(update=dict((changed,)))
    elif case.startswith("symbolic"):
        target = DEFAULT if case.endswith("default") else PLANNING

        def observed(repo, ref):
            if ref == target:
                raise ValidationRejected("The same-OID ref is symbolic.")
            return intake.refs[ref]

        monkeypatch.setattr(provisional_plan, "read_enumerated_direct_ref", observed)
    elif case == "hosted":
        intake.installation.code_remote = "origin"
    elif case == "shared":
        intake.installation.store = intake.installation.store.model_copy(
            update={"planning_remote": "origin"}
        )
    else:
        intake.refs[DEFAULT] = "f" * 40
    result = intake.qualify(operation, path=path, probe=probe)
    assert result.preflight.outcome == PreflightOutcome.UNAVAILABLE
    assert result.preflight.reason == "attempt-preflight-unavailable"
    assert intake.graph.logs[JOURNAL] == intake.raw


@pytest.fixture
def c26_plan(intake):
    """Capture the real C26 output using already validated, immutable round inputs."""
    from hashlib import sha256
    from json import dumps

    from aitm_core.models.common import CommandResult
    from aitm_core.reviews.importer import ReviewImport
    from aitm_core.reviews.native import ValidatedBundle
    from aitm_core.reviews.portable import (
        Original,
        PortableManifest,
        PortableResponse,
        ReconstructedReview,
        ReconstructedRound,
    )
    from aitm_core.reviews.turns import LevelRecord, ReviewContext, complete_review
    from aitm_core.store.backend import OperationResult
    from aitm_core.store.workspace import digest

    intake.content[PLAN] = CONTENT
    intake.current.lease = intake.lease.model_copy(
        update={
            "paths": (
                intake.lease.paths[0].model_copy(update={"digest": digest(CONTENT)}),
                intake.lease.paths[1],
            ),
        }
    )
    captured = []

    def publish(operation, snapshot):
        captured.append(operation)
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id, local=LocalOutcome.COMPLETED
            ),
            snapshot,
        )

    ctx = ReviewContext(
        SimpleNamespace(
            read=lambda snapshot, paths: intake.repo.read_blobs(snapshot.tree, paths)
        ),
        intake.snapshot,
        intake.request.owner,
        intake.request.policy_digest,
        "portable-c26",
        NOW,
        publish,
    )
    identity = {"story": 1, "level": "sar", "artifact_path": PLAN}
    raw_digest = f"sha256:{digest(CONTENT)}"
    manifest = PortableManifest.model_validate(
        {
            "schema": "aitm.review-manifest/v0",
            **identity,
            "base_digest": raw_digest,
            "final_digest": raw_digest,
            "rounds": 1,
            "outcome": "exhausted",
        }
    )
    raw_manifest = manifest.model_dump_json(by_alias=True).encode()
    originals = [
        Original("review-manifest.md", raw_manifest),
        Original("patch-000.diff", b"initial"),
        Original("patch-001.diff", b""),
    ]
    turns = []
    for role in ("reviewer", "author"):
        data = {
            "schema": "aitm.review-response/v0",
            **identity,
            "round": 1,
            "role": role,
            "artifact_digest": raw_digest,
            f"{role}_session": role,
            "submitted_at": NOW,
            "agent": {
                "host": "fixture",
                "provider": role,
                "model_id": "fixture",
                "effort": "high",
            },
        }
        if role == "author":
            data["patch"] = "patch-001.diff"
        turn = PortableResponse.model_validate(data)
        turns.append(turn)
        body = "\n## Decision\n\naccepted\n" if role == "reviewer" else ""
        originals.append(
            Original(
                f"{role}-response-1.md", f"---\n{dumps(data)}\n---\n{body}".encode()
            )
        )
    bundle = ValidatedBundle(
        ReconstructedReview(
            manifest,
            CONTENT,
            CONTENT,
            (ReconstructedRound(*turns, CONTENT, CONTENT),),
            tuple(originals),
        ),
        "sar",
        "declared-manual",
    )
    level = LevelRecord(
        ctx, 1, f"review-1-{sha256(raw_manifest).hexdigest()[:24]}", PLAN, "sar"
    )
    result = complete_review(level, bundle, additional_reads=(PLAN,))
    assert result.command.local == LocalOutcome.COMPLETED
    (raw_operation,) = captured
    operation = raw_operation.model_copy(
        update={
            "intent": raw_operation.intent.model_copy(update={"kind": "review.import"})
        }
    )
    request = ReviewImport(ctx, SimpleNamespace(), 1, PLAN, "b", 1, "writer")
    return SimpleNamespace(
        operation=operation,
        proof=provisional_plan.PlanReview(request, bundle, digest(CONTENT)),
        record_id=level.record_id,
        manifest=f"{level.capsule}/review-manifest.md",
    )


@pytest.mark.parametrize(
    "case",
    ("exact", "forged-capsule", "extra-blob", "auxiliary-deletion", "wrong-actor"),
)
def test_c26_import_admits_the_exact_validated_capsule(intake, c26_plan, case):
    from aitm_core.models.events import validate_envelope
    from aitm_core.models.operations import BlobWrite, ReadExpectation, RelatedWriteSet

    op = c26_plan.operation
    if case == "forged-capsule":
        writes = tuple(
            write.model_copy(update={"content": b"not the reviewed original"})
            if write.path == c26_plan.manifest
            else write
            for write in op.change.writes
        )
        op = op.model_copy(
            update={"change": op.change.model_copy(update={"writes": writes})}
        )
    elif case in {"extra-blob", "auxiliary-deletion"}:
        path = c26_plan.manifest.replace("review-manifest.md", "unrecognized.txt")
        op = op.model_copy(
            update={
                "change": RelatedWriteSet(
                    read_set=(
                        *op.change.read_set,
                        ReadExpectation(path=path, digest=None),
                    ),
                    writes=(
                        *op.change.writes,
                        BlobWrite(
                            path=path,
                            content=None
                            if case == "auxiliary-deletion"
                            else b"arbitrary",
                        ),
                    ),
                    events=op.change.events,
                )
            }
        )
    elif case == "wrong-actor":
        (batch,) = op.change.events
        first, *others = batch.records
        event = validate_envelope(first)
        changed = event.model_copy(
            update={"actor": event.actor.model_copy(update={"session": "different"})}
        )
        op = op.model_copy(
            update={
                "change": op.change.model_copy(
                    update={
                        "events": (
                            batch.model_copy(
                                update={
                                    "records": (
                                        changed.model_dump_json(
                                            exclude_none=True
                                        ).encode(),
                                        *others,
                                    )
                                }
                            ),
                        )
                    }
                )
            }
        )
    result = intake.qualify(op, proof=c26_plan.proof)
    assert result.preflight.outcome == (
        PreflightOutcome.PASSED if case == "exact" else PreflightOutcome.UNAVAILABLE
    )
    assert intake.graph.logs[JOURNAL] == intake.raw


@pytest.mark.parametrize(
    "case", ("exact", "retained-map", "wrong-map", "wrong-map-digest", "wrong-plan")
)
def test_c26_acceptance_permits_only_exact_content_addressed_identity_map(
    intake, c26_plan, case
):
    from hashlib import sha256
    from json import dumps

    from aitm_core.documents import canonicalize
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.models.events import EventEnvelope
    from aitm_core.models.operations import (
        BlobWrite,
        EventAppend,
        ReadExpectation,
        RelatedWriteSet,
    )
    from aitm_core.reviews.acceptance import ReviewRecord
    from aitm_core.store.workspace import digest

    identity_map = b'{"evidence":"fixture","bindings":[]}'
    mapping_digest = sha256(identity_map).hexdigest()
    map_path = f".aitm/stories/000/1/evidence/review-identities/{mapping_digest}.json"
    intake.content[c26_plan.manifest] = b"exact reviewed manifest"
    if case == "retained-map":
        intake.content[map_path] = identity_map
    reads = tuple(
        ReadExpectation(path=path, digest=digest(intake.content.get(path)))
        for path in (JOURNAL, PLAN, c26_plan.manifest, map_path)
    )
    state = intake.graph.states[1]
    fact = {
        "role": "plan",
        "path": PLAN,
        "canonical_version": "aitm.authored-content/v1",
        "canonical_digest": canonicalize(CONTENT, DocumentSchema()).canonical_sha256,
        "raw_digest": digest(CONTENT) if case != "wrong-plan" else "f" * 64,
        "review_refs": [c26_plan.manifest, map_path],
        "levels": ["sar"],
        "source_planning_sha": intake.snapshot.revision,
        "policy_digest": intake.request.policy_digest,
        "plan_generation": 1,
    }
    event = EventEnvelope(
        v=1,
        id="accepted-plan",
        ts=NOW,
        type="core.doc.accepted",
        story=1,
        actor=intake.request.owner.actor,
        operation_id="accept-plan",
        sequence=state.next_sequence,
        prior_log_digest=state.prior_log_digest,
        policy_digest=intake.request.policy_digest,
        data=fact,
    )
    writes = (
        ()
        if case == "retained-map"
        else (
            BlobWrite(
                path=map_path,
                content=identity_map if case != "wrong-map" else b"altered",
            ),
        )
    )
    op = c26_plan.operation.model_copy(
        update={
            "operation_id": event.operation_id,
            "intent": c26_plan.operation.intent.model_copy(
                update={
                    "kind": "plan.accept",
                    "related_preconditions": reads,
                    "payload": dumps(
                        {
                            "identity_mapping": {
                                "path": map_path,
                                "sha256": mapping_digest
                                if case != "wrong-map-digest"
                                else "f" * 64,
                            }
                        }
                    ).encode(),
                }
            ),
            "change": RelatedWriteSet(
                read_set=reads,
                writes=writes,
                events=(
                    EventAppend(
                        story=1,
                        records=(event.model_dump_json(exclude_none=True).encode(),),
                    ),
                ),
            ),
        }
    )
    proof = provisional_plan.PlanAcceptance(
        (ReviewRecord(c26_plan.record_id, c26_plan.proof.bundle),), identity_map, None
    )
    result = intake.qualify(op, proof=proof)
    assert result.preflight.outcome == (
        PreflightOutcome.PASSED
        if case in {"exact", "retained-map"}
        else PreflightOutcome.UNAVAILABLE
    )
    assert intake.graph.logs[JOURNAL] == intake.raw


@pytest.mark.parametrize(
    ("mode", "outcome"),
    (("enforce", PreflightOutcome.BLOCKED), ("advisory", PreflightOutcome.PASSED)),
)
def test_measured_overrun_runs_before_provisional_exception(
    intake, monkeypatch, mode, outcome
):
    from aitm_core.rules import trips

    def unexpected_scope(*args):
        pytest.fail("Qualified activity must stay on the normal C31 path.")

    monkeypatch.setattr(
        trips,
        "engagement",
        lambda *args, **kwargs: SimpleNamespace(
            confirmed_overrun=True, measured_millis=1001
        ),
    )
    monkeypatch.setattr(
        provisional_plan.ProvisionalPlanIntake, "permits", unexpected_scope
    )
    op = intake.operation()
    scope = provisional_plan.ProvisionalPlanIntake(
        SimpleNamespace(), intake.checked, intake.snapshot, op.owner, op, PLAN
    )
    result = preflight_attempt(
        OperationContext(op, intake.snapshot, (intake.attempt,)),
        intake.graph,
        (),
        datetime.fromisoformat(NOW),
        mode,
        provisional_plan=scope,
    )
    assert result.preflight.outcome == outcome
    assert result.preflight.reason == result.cause == "time-limit"
    assert result.measured_millis == 1001


def test_installed_c31_composition_uses_only_qualified_provisional_scope(
    intake, monkeypatch
):
    from aitm_core import relationships, services

    monkeypatch.setattr(
        relationships, "read_graph", lambda repo, snapshot: intake.graph
    )
    op = intake.operation()
    scope = provisional_plan.ProvisionalPlanIntake(
        # This fixture's issuer built the scoped workspace for the selected Plan.
        intake.workspace,
        intake.checked,
        intake.snapshot,
        op.owner,
        op,
        PLAN,
    )
    result, _ = services.installed_attempt_observation(
        intake.repo,
        OperationContext(op, intake.snapshot, (intake.attempt,)),
        intake.request.profile,
        "advisory",
        services.ServicePorts(provisional_plan=scope),
        datetime.fromisoformat(NOW),
    )
    assert result.preflight.outcome == PreflightOutcome.PASSED
    assert result.preflight.reason == "activity-unknown"
    assert result.measured_millis is None


def test_terminal_recovery_fence_precedes_any_provisional_exception(
    intake, monkeypatch
):
    from tests.unit.test_c61 import authority

    typed = authority.__wrapped__()
    closed = intake.attempt.model_copy(
        update={
            "closed": True,
            "recovery": typed.model_copy(
                update={
                    "attempt": intake.attempt.started.attempt,
                    "origin": typed.origin.model_copy(update={"story": 1}),
                }
            ),
        },
    )
    state = intake.graph.states[1]
    domain = state.domains["attempts"].model_copy(
        update={"attempts": {closed.started.attempt: closed}}
    )
    intake.graph.states[1] = replace(
        state, domains={**state.domains, "attempts": domain}
    )

    def unexpected_scope(*args):
        pytest.fail("The terminal recovery fence must decide before the exception.")

    monkeypatch.setattr(
        provisional_plan.ProvisionalPlanIntake, "permits", unexpected_scope
    )
    op = intake.operation()
    proof = provisional_plan.ProvisionalPlanIntake(
        intake.workspace, intake.checked, intake.snapshot, op.owner, op, PLAN
    )
    result = preflight_attempt(
        OperationContext(op, intake.snapshot, (closed,)),
        intake.graph,
        None,
        datetime.fromisoformat(NOW),
        "advisory",
        provisional_plan=proof,
    )
    assert result.preflight.outcome == PreflightOutcome.BLOCKED
    assert result.preflight.reason == "recovery-consumption-required"


def test_verified_delivery_fence_blocks_a_scoped_plan_write(intake, monkeypatch):
    from aitm_core import relationships, services
    from tests.unit.test_c103_delivery_fence import fenced

    state = intake.graph.states[1]
    prior = fenced("verified").domains["evidence"]
    facts = {
        key: tuple(
            SimpleNamespace(
                payload=row.payload.model_copy(
                    update={"attempt": intake.attempt.started.attempt}
                )
            )
            for row in rows
        )
        for key, rows in prior.facts.items()
    }
    intake.graph.states[1] = replace(
        state,
        domains={
            **state.domains,
            "evidence": replace(prior, story_id=1, facts=facts),
        },
    )
    monkeypatch.setattr(
        relationships, "read_graph", lambda repo, snapshot: intake.graph
    )

    def unexpected_scope(*args):
        pytest.fail("The verified delivery fence must decide before the exception.")

    monkeypatch.setattr(
        provisional_plan.ProvisionalPlanIntake, "permits", unexpected_scope
    )
    op = intake.operation()
    proof = provisional_plan.ProvisionalPlanIntake(
        intake.workspace, intake.checked, intake.snapshot, op.owner, op, PLAN
    )
    result, _ = services.installed_attempt_observation(
        intake.repo,
        OperationContext(op, intake.snapshot, (intake.attempt,)),
        intake.request.profile,
        "advisory",
        services.ServicePorts(provisional_plan=proof),
        datetime.fromisoformat(NOW),
    )
    assert result.preflight.outcome == PreflightOutcome.BLOCKED
    assert result.preflight.reason == "verified-delivery-mutation-fenced"


def test_cas_read_conflict_precedes_any_provisional_write_grant(intake):
    from aitm_core.services import ServicePorts
    from aitm_core.store.backend import evaluate_operation
    from aitm_core.store.sync import CATEGORIES

    def unexpected_write(*args):
        pytest.fail("A stale read must stop before authorization or C31.")

    op = intake.operation()
    proof = provisional_plan.ProvisionalPlanIntake(
        intake.workspace, intake.checked, intake.snapshot, op.owner, op, PLAN
    )
    result = evaluate_operation(
        op,
        intake.snapshot,
        {JOURNAL: intake.raw, PLAN: b"Competing Plan."},
        ports=ServicePorts(
            write_authorization=unexpected_write, provisional_plan=proof
        ),
        categories=CATEGORIES,
    )
    assert result.outcome == LocalOutcome.CONFLICT
    assert result.reason == "read-set-changed"
    assert intake.graph.logs[JOURNAL] == intake.raw


def test_known_empty_activity_stays_on_the_existing_c31_path(intake, monkeypatch):
    def unexpected_scope(*args):
        pytest.fail(
            "Known activity observations must never ask for a provisional exception."
        )

    monkeypatch.setattr(
        provisional_plan.ProvisionalPlanIntake, "permits", unexpected_scope
    )
    op = intake.operation()
    proof = provisional_plan.ProvisionalPlanIntake(
        intake.workspace, intake.checked, intake.snapshot, op.owner, op, PLAN
    )
    result = preflight_attempt(
        OperationContext(op, intake.snapshot, (intake.attempt,)),
        intake.graph,
        (),
        datetime.fromisoformat(NOW),
        "advisory",
        provisional_plan=proof,
    )
    assert result.preflight.outcome == PreflightOutcome.PASSED
    assert result.preflight.reason is None and result.cause is None


@pytest.mark.parametrize(
    ("case", "outcome", "reason"),
    (
        ("stale-review", LocalOutcome.REFUSED, "missing review levels for"),
        ("authored-moved", LocalOutcome.CONFLICT, "authored document changed"),
    ),
)
def test_provisional_plan_acceptance_keeps_existing_c26_holds(
    intake, c26_plan, policy, case, outcome, reason
):
    from aitm_core.reviews.acceptance import (
        DocumentInput,
        ReviewRecord,
        accept_document,
    )

    changed = CONTENT + b"\nA later authored change.\n"
    if case == "authored-moved":
        intake.content[PLAN] = changed

    def unexpected_publish(*args):
        pytest.fail(
            "A C26 refusal or conflict cannot reach the provisional C31 permission."
        )

    proof = c26_plan.proof
    context = replace(proof.request.context, publish=unexpected_publish)
    result = accept_document(
        "plan",
        (ReviewRecord(c26_plan.record_id, proof.bundle),),
        DocumentInput(1, PLAN, "plan", changed if case == "stale-review" else CONTENT),
        policy,
        context=context,
        proof_paths=(),
    )
    assert result.command.local == outcome
    assert reason in result.reason
    assert result.snapshot == intake.snapshot
    assert intake.content[JOURNAL] == intake.raw
    assert current_attempt(intake.graph.states[1]) == intake.attempt
