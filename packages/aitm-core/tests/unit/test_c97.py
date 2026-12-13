"""Configured transition preparation uses a published, scoped intent."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from types import SimpleNamespace

import pytest

from aitm_core.cli.lifecycle import handle
from aitm_core.events import core_reducers, fold
from aitm_core.ext.api import CapabilitySlot
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.guards import GuardDecision, ImplementationBinding
from aitm_core.machine.preparation import PREPARATION_INTENT, PreparationReceipt
from aitm_core.machine.profile import WorkflowProfile
from aitm_core.machine.transitions import explain, transition
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.operations import BlobWrite, ReadExpectation, RelatedWriteSet
from aitm_core.services import ServicePorts
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.workspace import Workspace
from tests.integration.test_c28 import PLAN, PROFILE
from tests.integration.test_c29 import append
from tests.support.c07 import WORKFLOW
from tests.support.lifecycle_workflows import lifecycle_workspace as lifecycle_workspace
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import EVENTS, graduated
from tests.unit.test_c28_transitions import context as context
from tests.unit.test_c28_transitions import replay
from tests.unit.test_c91 import BINDING, CANDIDATE, CLOSEOUT, PICKUP, TERMINAL, document

ACTION = "core.dev.prepare-binding"
RELATED = ".aitm/pickup.txt"
SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)


@pytest.fixture
def prepared_context(context):
    raw = document()
    raw["states"][3]["action"] = []
    raw["edges"].pop(1)
    raw["states"][1]["onExit"] = []
    raw["edges"][0]["guards"] = [PICKUP]
    raw["edges"][0]["prepare"] = [ACTION]
    registry = load_extensions(
        SimpleNamespace(config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))),
        builtins=[
            *(
                CapabilitySlot(
                    id=rule, version=1, kind="guard", placements=("onEnter", "onExit")
                )
                for rule in (PICKUP, BINDING, CANDIDATE, CLOSEOUT, TERMINAL)
            ),
            CapabilitySlot(
                id=ACTION,
                version=1,
                kind="action",
                placements=("action",),
                execution="requested",
            ),
        ],
    )
    trace = []
    effects = []
    publications = []

    def guard(call):
        if call.identifier == PICKUP:
            blob = context.backend.read(call.snapshot, (RELATED,))[RELATED]
            return GuardDecision(
                "pass",
                "jit-current",
                reads=(
                    ReadExpectation(
                        path=RELATED,
                        digest=sha256(blob).hexdigest() if blob is not None else None,
                    ),
                ),
                plan_generation=2,
                source=SOURCE,
            )
        assert call.identifier == BINDING
        trace.append("verify-binding")
        proof = ImplementationBinding(
            call.snapshot,
            1,
            context.owner.binding,
            context.owner.generation,
            "refs/heads/story/one",
            SOURCE,
            call.story.delivery_target,
            "prepared-attempt",
        )
        return GuardDecision("pass", "binding-current", binding=proof)

    def apply(operation, expected):
        if operation.intent.kind == PREPARATION_INTENT:
            publications.append(operation)
            trace.append("publish")
        else:
            trace.append("enter")
        outcome = context.backend.transact(operation, expected)
        return replace(
            outcome,
            command=outcome.command.model_copy(
                update={"publication": PublicationOutcome.VERIFIED}
            ),
        )

    def effect(intent):
        trace.append("effect")
        effects.append(intent)
        state = replay(context).domains
        assert state["lifecycle"].workflow_state.state_id == "plan"
        assert "attempts" not in state
        retained = context.backend.read(context.backend.snapshot(), (intent.path,))[
            intent.path
        ]
        assert retained == intent.model_dump_json().encode()
        return PreparationReceipt(intent.digest, ("provider-receipt",))

    request = replace(
        context,
        profile=WorkflowProfile.model_validate(raw),
        registry=registry,
        guard=guard,
        source=SOURCE,
        binding_ref="refs/heads/story/one",
        binding_attempt="prepared-attempt",
        latest_snapshot=context.backend.snapshot,
        transact=apply,
        preparation=effect,
    )
    return request, trace, effects, publications


def test_explain_never_publishes_or_dispatches_but_transition_prepares(
    prepared_context,
):
    request, trace, effects, publications = prepared_context
    assert explain(request).outcome == LocalOutcome.UNAVAILABLE
    assert "publish" not in trace and "effect" not in trace
    trace.clear()
    result = transition(request)
    assert result.command.local == LocalOutcome.COMPLETED, result.reason
    assert trace == ["publish", "effect", "verify-binding", "enter"]
    assert len(effects) == len(publications) == 1
    assert len(publications[0].change.events) == 0
    state = replay(request).domains
    assert state["lifecycle"].workflow_state.state_id == "dev"
    assert "attempts" in state


@pytest.mark.parametrize(
    "publication", [PublicationOutcome.PENDING, PublicationOutcome.NOT_APPLICABLE]
)
def test_inexact_publication_never_dispatches(prepared_context, publication):
    request, _, effects, _ = prepared_context

    def apply(operation, expected):
        outcome = request.transact(operation, expected)
        return replace(
            outcome,
            command=outcome.command.model_copy(update={"publication": publication}),
        )

    result = transition(replace(request, transact=apply))
    assert result.command.publication == publication
    assert result.command.local != LocalOutcome.COMPLETED
    assert not effects
    assert "attempts" not in replay(request).domains


def test_blocked_edge_pickup_holds_even_in_advisory(prepared_context):
    request, _, effects, publications = prepared_context

    def guard(call):
        if call.identifier == PICKUP:
            return GuardDecision("blocked", "changed-jit")
        return request.guard(call)

    result = transition(replace(request, mode="advisory", guard=guard))
    assert result.command.local == LocalOutcome.REFUSED
    assert not publications and not effects
    assert "attempts" not in replay(request).domains


def test_restarted_retry_preserves_stable_intent_after_missing_acknowledgement(
    prepared_context,
):
    request, _, effects, publications = prepared_context

    def lose_ack(intent):
        request.preparation(intent)
        return None

    result = transition(replace(request, preparation=lose_ack))
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert replay(request).domains["lifecycle"].workflow_state.state_id == "plan"
    new_request = replace(request, operation_id="fresh-cli-identity")
    assert transition(new_request).command.local == LocalOutcome.COMPLETED
    assert effects[0] == effects[1]
    assert len(publications) == 2
    assert publications[0] == publications[1]


def test_repin_after_effect_holds_stale_read_even_when_guard_passes(prepared_context):
    request, trace, _, publications = prepared_context

    def effect(intent):
        result = request.preparation(intent)
        operation = publications[0]
        read = ReadExpectation(path=RELATED, digest=None)
        interference = replace_write(operation, "interference", read)
        assert (
            request.backend.transact(
                interference, request.backend.snapshot()
            ).command.local
            == LocalOutcome.COMPLETED
        )
        return result

    result = transition(replace(request, preparation=effect))
    assert result.command.local == LocalOutcome.CONFLICT
    assert trace[-1] != "enter"
    assert "attempts" not in replay(request).domains


def replace_write(operation, name, read):
    return operation.model_copy(
        update={
            "operation_id": name,
            "intent": operation.intent.model_copy(
                update={"related_preconditions": (read,)}
            ),
            "change": RelatedWriteSet(
                read_set=(read,),
                writes=(BlobWrite(path=read.path, content=b"changed"),),
            ),
        }
    )


@pytest.mark.parametrize("before_effect", [True, False])
def test_trip_preflight_holds_at_both_boundaries(prepared_context, before_effect):
    request, _, effects, _ = prepared_context

    def preflight():
        if before_effect or effects:
            return CommandResult(
                operation_id=request.operation_id,
                local=LocalOutcome.REFUSED,
                evidence=("qualified-trip",),
            )
        return None

    result = transition(replace(request, preparation_preflight=preflight))
    assert result.command.local == LocalOutcome.REFUSED
    assert result.command.evidence == ("qualified-trip",)
    assert len(effects) == int(not before_effect)
    assert "attempts" not in replay(request).domains


@pytest.mark.parametrize("interfere", [False, True])
def test_cas_retry_rechecks_scope_without_redispatch(prepared_context, interfere):
    request, trace, effects, publications = prepared_context
    calls = []

    def transact(operation, expected):
        if operation.intent.kind == PREPARATION_INTENT:
            return request.transact(operation, expected)
        calls.append(operation)
        if len(calls) == 1:
            path = RELATED if interfere else ".aitm/unrelated.txt"
            operation = publications[0]
            read = ReadExpectation(path=path, digest=None)
            assert (
                request.backend.transact(
                    replace_write(operation, "interference", read), expected
                ).command.local
                == LocalOutcome.COMPLETED
            )
            # The normal CAS now sees a stale expected snapshot.
            return request.transact(calls[0], expected)
        return request.transact(operation, expected)

    result = transition(replace(request, transact=transact))
    assert len(effects) == 1
    assert trace.count("enter") == (1 if interfere else 2)
    if interfere:
        assert result.command.local == LocalOutcome.CONFLICT
        assert "attempts" not in replay(request).domains
    else:
        assert result.command.local == LocalOutcome.COMPLETED
        assert "attempts" in replay(request).domains


def test_missing_adapter_holds_without_publishing(prepared_context):
    request, _, effects, publications = prepared_context
    result = transition(replace(request, preparation=None))
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert not effects and not publications


def test_post_prepare_binding_still_must_be_current(prepared_context):
    request, trace, effects, _ = prepared_context

    def guard(call):
        if call.identifier == BINDING:
            return GuardDecision("unavailable", "new-binding-not-observed")
        return request.guard(call)

    result = transition(replace(request, mode="advisory", guard=guard))
    assert len(effects) == 1
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert "enter" not in trace and "attempts" not in replay(request).domains


@pytest.mark.parametrize("fault", ["wrong-digest", "empty-proof", "lost-ack"])
def test_unverified_effect_proof_holds(prepared_context, fault):
    request, trace, _, _ = prepared_context

    def effect(intent):
        if fault == "wrong-digest":
            return PreparationReceipt("a" * 64, ("foreign",))
        if fault == "lost-ack":
            raise OSError("unverified acknowledgement")
        return PreparationReceipt(intent.digest, ())

    result = transition(replace(request, preparation=effect))
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert "enter" not in trace


def test_pre_effect_repin_prevents_dispatch_after_publish_drift(prepared_context):
    request, _, effects, _ = prepared_context

    def transact(operation, expected):
        outcome = request.transact(operation, expected)
        if operation.intent.kind == PREPARATION_INTENT:
            read = ReadExpectation(path=RELATED, digest=None)
            moved = request.backend.transact(
                replace_write(operation, "external-edit", read),
                request.backend.snapshot(),
            )
            assert moved.command.local == LocalOutcome.COMPLETED
        return outcome

    result = transition(replace(request, transact=transact))
    assert result.command.local == LocalOutcome.CONFLICT
    assert not effects


@pytest.mark.parametrize(
    ("lease_mode", "frontier", "backfilled"),
    [
        ("planning", None, False),
        ("implementation", None, False),
        ("implementation", None, True),
        ("implementation", ContinuityStatus.STALE, False),
        ("implementation", ContinuityStatus.UNKNOWN, False),
        ("implementation", "stale-ref", False),
    ],
)
def test_installed_promote_uses_only_current_scoped_preparation(
    lifecycle_worktree, monkeypatch, lease_mode, frontier, backfilled
):
    raw_profile = PROFILE.replace(
        b'operation = "core.attempt.begin-or-resume"',
        b'operation = "core.attempt.begin-or-resume"\n'
        b'prepare = ["core.dev.prepare-binding"]',
    )
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(raw_profile).hexdigest(),
        "state_id": "plan",
        "label": "Prepare work",
    }
    initial["data"]["delivery_target"] = {
        "repository": "destination",
        "ref": "refs/heads/trunk",
    }
    target = initial["data"]["delivery_target"]
    if backfilled:
        initial["data"].pop("delivery_target")
    history = dumps(initial).encode() + b"\n"
    if backfilled:
        history = append(
            history,
            "core.delivery.target-backfilled",
            {
                "source": {
                    "repository": "destination",
                    "ref": "refs/heads/story/prepared",
                },
                "target": target,
                "observed_commit": "a" * 40,
                "evidence": ["fixture:authorized-backfill"],
            },
        )
    fixture = lifecycle_worktree({EVENTS: history, PLAN: b"Shared plan\n"})
    repository = fixture.repo
    repository.code = repository.create_commit(
        repository.code, {WORKFLOW: raw_profile}, "Fixture preparation slot"
    )
    if lease_mode == "implementation":
        branch = "refs/heads/story/prepared"
        repository.outbound[branch] = repository.code.revision
        monkeypatch.setattr(
            repository,
            "commit_tree_oid",
            lambda commit: repository.read_tree(commit).tree,
        )
        binding = Binding(
            identity="c97-implementation",
            generation=1,
            anchor=fixture.installation.store,
            scope=StoryRef(story=16),
            purpose="implementation",
            session="writer",
            worktree=str(repository.root),
            git_directory=str(repository.root),
            planning=SourceSnapshot(
                commit=repository.tip().revision, tree=repository.tip().tree
            ),
            paths=(),
            attempt="prepared-attempt",
            branch=branch,
            source=SourceSnapshot(
                commit=repository.code.revision, tree=repository.code.tree
            ),
        )
        Workspace(fixture.installation).persist(binding)
        lease = binding.model_dump()
    else:
        lease = loads(
            fixture.cli(
                repository.root, "bind", "16", "--session", "writer", "--path", PLAN
            )["evidence"][0]
        )
    original = repository.shared
    real_refresh = fetch.refresh_refs
    publication_observations = []

    def refresh(request):
        result = real_refresh(request)
        if repository.shared != original:
            publication_observations.append(result.shared.valid_tip)
            if frontier == "stale-ref":
                repository.outbound[branch] = repository.genesis.revision
            if (
                isinstance(frontier, ContinuityStatus)
                and len(publication_observations) > 1
            ):
                return result.model_copy(
                    update={"shared": replace(result.shared, status=frontier)}
                )
        return result

    calls = []

    def prepare(intent):
        current = repository.read_blobs(repository.shared.tree, (EVENTS, intent.path))
        assert current[EVENTS] == history
        assert current[intent.path] == intent.content
        assert intent.scope.target.model_dump() == target
        calls.append(intent.identity)
        return PreparationReceipt(intent.digest, ("qualified-effect",))

    def observe(call, lease):
        assert calls, "binding observation must follow the preparation effect"
        return ImplementationBinding(
            call.snapshot,
            16,
            lease.identity,
            lease.generation,
            lease.branch,
            lease.source,
            call.story.delivery_target,
            lease.attempt,
        )

    monkeypatch.chdir(repository.root)
    command = handle(
        ("promote",),
        (
            "16",
            "--binding",
            lease["identity"],
            "--generation",
            str(lease["generation"]),
            "--session",
            "writer",
        ),
        ports=ServicePorts(
            transition_preparation=prepare,
            implementation_binding=observe,
            policy_refresh=refresh,
            kind_requirements=lambda call: GuardDecision(
                "pass", "qualified-plan", plan_generation=1
            ),
        ),
    )
    raw = repository.read_blobs(repository.tip().tree, (EVENTS,))[EVENTS]
    if lease_mode == "planning":
        assert command.local == LocalOutcome.UNAVAILABLE
        assert command.evidence[-1] == "qualified-implementation-lease-unavailable"
        assert not calls and not publication_observations and raw == history
    elif frontier == "stale-ref":
        assert command.local == LocalOutcome.CONFLICT, command
        assert (
            "Pinned implementation source changed before preparation."
            in command.evidence
        )
        assert not calls and raw == history
        assert publication_observations
    elif frontier is not None:
        assert command.local == LocalOutcome.UNAVAILABLE, command
        assert "transition_preparation" in command.evidence[-1]
        assert not calls and raw == history
        assert publication_observations
    else:
        assert command.local == LocalOutcome.COMPLETED, command
        assert command.publication == PublicationOutcome.VERIFIED
        assert len(calls) == 1
        domains = fold(raw.splitlines(keepends=True), core_reducers()).domains
        assert domains["lifecycle"].workflow_state.state_id == "dev"
        assert domains["attempts"].current_attempt == "prepared-attempt"


def test_renewed_pickup_basis_reuses_effect_under_new_published_intent(
    prepared_context,
):
    request, _, effects, publications = prepared_context
    resources = set()

    def effect(intent):
        result = request.preparation(intent)
        if intent.identity in resources:
            return result
        resources.add(intent.identity)
        read = ReadExpectation(path=RELATED, digest=None)
        changed = replace_write(publications[0], "changed-pickup-basis", read)
        assert (
            request.backend.transact(changed, request.backend.snapshot()).command.local
            == LocalOutcome.COMPLETED
        )
        return result

    first = transition(replace(request, preparation=effect))
    assert first.command.local == LocalOutcome.CONFLICT
    assert replay(request).domains["lifecycle"].workflow_state.state_id == "plan"

    def renewed_guard(call):
        decision = request.guard(call)
        if call.identifier == PICKUP:
            return replace(decision, plan_generation=decision.plan_generation + 1)
        return decision

    renewed = replace(
        request, operation_id="new-pickup", preparation=effect, guard=renewed_guard
    )
    assert transition(renewed).command.local == LocalOutcome.COMPLETED
    assert len(effects) == len(publications) == 2
    assert effects[0].path != effects[1].path
    assert effects[0].identity == effects[1].identity
    assert len(resources) == 1


def test_final_guards_cannot_replace_the_prepared_plan_generation(prepared_context):
    request, trace, effects, _ = prepared_context
    pickup_calls = []

    def guard(call):
        decision = request.guard(call)
        if call.identifier == PICKUP:
            pickup_calls.append(call.snapshot)
            if len(pickup_calls) >= 4:
                return replace(decision, plan_generation=decision.plan_generation + 1)
        return decision

    result = transition(replace(request, guard=guard))
    assert len(effects) == 1 and len(pickup_calls) == 4, (
        result.reason,
        result.command,
        [(x.guard, x.code) for x in result.guards],
    )
    assert result.command.local == LocalOutcome.CONFLICT
    assert "enter" not in trace


def test_verified_publication_for_another_operation_cannot_dispatch(prepared_context):
    request, _, effects, _ = prepared_context

    def transact(operation, expected):
        result = request.transact(operation, expected)
        return replace(
            result,
            command=result.command.model_copy(update={"operation_id": "unrelated"}),
        )

    result = transition(replace(request, transact=transact))
    assert result.command.local == LocalOutcome.INTEGRITY_ERROR
    assert result.reason == "transition-preparation-publication-identity-mismatch"
    assert not effects


def test_conflicting_retained_manifest_stops_before_publication_retry(prepared_context):
    request, _, effects, publications = prepared_context

    def corrupt(operation, expected):
        wrong_bytes = operation.change.writes[0].model_copy(
            update={"content": b"other"}
        )
        conflicting = operation.model_copy(
            update={
                "operation_id": "foreign-intent",
                "change": operation.change.model_copy(
                    update={"writes": (wrong_bytes,)}
                ),
            }
        )
        changed = request.backend.transact(conflicting, expected)
        assert changed.command.local == LocalOutcome.COMPLETED
        return replace(
            changed,
            command=changed.command.model_copy(
                update={
                    "operation_id": operation.operation_id,
                    "publication": PublicationOutcome.VERIFIED,
                }
            ),
        )

    first = transition(replace(request, transact=corrupt))
    second = transition(replace(request, operation_id="new-command"))
    assert first.command.local == second.command.local == LocalOutcome.CONFLICT
    assert not effects and not publications


@pytest.mark.parametrize("branch", ["refs/heads/trunk", "trunk"])
def test_unqualified_literal_work_branch_never_publishes_or_dispatches(
    prepared_context, branch
):
    request, _, effects, publications = prepared_context
    result = transition(replace(request, binding_ref=branch))
    assert result.command.local == LocalOutcome.UNAVAILABLE
    assert result.reason == "qualified-implementation-lease-unavailable"
    assert not effects and not publications


@pytest.mark.parametrize("when", ["after-effect", "after-cas-conflict", "unchanged"])
@pytest.mark.parametrize(
    ("path", "initially_present"),
    [
        (".aitm/managed/" + "1" * 64 + "/revision-8.json", True),
        (".aitm/managed/" + "1" * 64 + "/revision-9.json", False),
        (".aitm/managed/" + "2" * 64 + "/revision-5.json", False),
        (".aitm/stories/000/1/evidence/provisioning/draft.json", True),
    ],
)
def test_managed_preparation_proof_must_remain_current_until_entry(
    prepared_context, when, path, initially_present
):
    request, _, effects, publications = prepared_context
    final_attempts = []
    original = b"verified managed proof"
    proof = ReadExpectation(
        path=path, digest=sha256(original).hexdigest() if initially_present else None
    )

    def write(expected, content, identity):
        from aitm_core.models.operations import story_event_path

        snapshot = request.backend.snapshot()
        pins = (expected,)
        if "/stories/" in path:
            story = story_event_path(request.story)
            raw = request.backend.read(snapshot, (story,))[story]
            pins = (*pins, ReadExpectation(path=story, digest=sha256(raw).hexdigest()))
        publication = publications[0]
        proposed = publication.model_copy(
            update={
                "operation_id": identity,
                "intent": publication.intent.model_copy(
                    update={"related_preconditions": pins}
                ),
                "change": RelatedWriteSet(
                    read_set=pins, writes=(BlobWrite(path=path, content=content),)
                ),
            }
        )
        changed = request.backend.transact(proposed, snapshot)
        assert changed.command.local == LocalOutcome.COMPLETED

    def effect(intent):
        receipt = request.preparation(intent)
        if initially_present:
            write(ReadExpectation(path=path, digest=None), original, "managed-proof")
        if when == "after-effect":
            write(proof, b"changed", "changed-managed-proof")
        return replace(receipt, reads=(proof, proof))

    def apply(operation, expected):
        if operation.intent.kind != PREPARATION_INTENT:
            final_attempts.append(operation)
            if when == "after-cas-conflict" and len(final_attempts) == 1:
                write(proof, b"changed", "changed-managed-proof")
        return request.transact(operation, expected)

    result = transition(replace(request, preparation=effect, transact=apply))
    assert len(effects) == 1
    assert len(final_attempts) == (0 if when == "after-effect" else 1)
    if when == "unchanged":
        assert result.command.local == LocalOutcome.COMPLETED
        assert "attempts" in replay(request).domains
    else:
        assert result.command.local == LocalOutcome.CONFLICT
        assert result.reason == "transition-preparation-proof-changed"
        assert replay(request).domains["lifecycle"].workflow_state.state_id == "plan"
        assert "attempts" not in replay(request).domains
    if final_attempts:
        change = final_attempts[0].change
        assert change.read_set.count(proof) == 1
        assert all(
            guard.read_set_digest == change.read_set_digest
            for guard in final_attempts[0].guards
        )


def test_contradictory_preparation_read_digests_hold_before_entry(prepared_context):
    request, trace, _, _ = prepared_context

    def effect(intent):
        receipt = request.preparation(intent)
        conflicting = ReadExpectation(path=intent.path, digest=None)
        return replace(receipt, reads=(intent.retained_read, conflicting))

    result = transition(replace(request, preparation=effect))
    assert result.command.local == LocalOutcome.CONFLICT
    assert result.reason == "transition-preparation-proof-changed"
    assert "enter" not in trace
    assert "attempts" not in replay(request).domains
