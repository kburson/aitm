"""Qualify the configured checkpoint without granting recovery custody."""

from json import dumps

import pytest

from aitm_core.machine import guards
from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
from aitm_core.machine.profile import WorkflowProfile
from tests.unit.test_c91 import document

CHECKPOINT = "core.recovery.terminal-checkpoint-current"


def workflow():
    values = document()
    for state in values["states"]:
        if state["id"] == "review":
            state["action"] = []
    values["lifecycle"]["reopen_evidence"] = "review"
    values["edges"].append(
        {
            "from": "complete",
            "to": "review",
            "kind": "reopen",
            "operation": "core.story.reopen",
            "guards": [CHECKPOINT],
        }
    )
    return values


@pytest.mark.parametrize("mode", ["advisory", "enforce"])
@pytest.mark.parametrize("registered", [True, False])
def test_checkpoint_profile_keeps_recovery_out_of_normal_guards(mode, registered):
    from types import SimpleNamespace

    from aitm_core.ext.registry import load_extensions

    profile = WorkflowProfile.model_validate(workflow())
    assert profile.evidence_reopen_edge(HOSTED_DELIVERY) in profile.transitions
    assert profile.evidence_reopen_edge(HOSTED_DELIVERY) not in profile.ordinary_edges
    builtins = [
        slot for slot in guards.BUILTIN_GUARDS if registered or slot.id != CHECKPOINT
    ]
    registered_slots = load_extensions(
        SimpleNamespace(
            config=SimpleNamespace(
                extensions=SimpleNamespace(enabled=()),
                guards=SimpleNamespace(mode=mode),
            )
        ),
        builtins=builtins,
    )
    result = validate_profile(profile, registered_slots, HOSTED_DELIVERY)
    assert result.valid and result.available == registered
    if not registered:
        (missing,) = result.problems
        assert missing.code == "capability-unavailable"
        assert missing.location == "complete->review.guards"


def test_checkpoint_slot_holds_without_its_dedicated_authority_producer():
    from types import SimpleNamespace

    def port(*_):
        pytest.fail("owner-specific authority was called")

    call = SimpleNamespace(identifier=CHECKPOINT, story=SimpleNamespace(kind="story"))
    answer = guards.core_guard(
        call, leaf_hours=4, kind_requirements=port, story_exit_guards=port
    )
    assert (answer.status, answer.code) == (
        "unavailable",
        "recovery-authority-producer-unavailable",
    )


def test_close_receipt_keeps_a_distinct_terminal_work_pin_in_canonical_bytes():
    from aitm_core.signoff import CloseReceipt

    base = {"commit": "a" * 40, "tree": "b" * 40}
    work = {"commit": "c" * 40, "tree": "d" * 40}
    prior = {
        "operation": "close",
        "story": 1,
        "attempt": "attempt",
        "generation": 2,
        "policy": "a" * 64,
        "workflow": {
            "workflow_id": "flow",
            "revision": "b" * 64,
            "state_id": "closed",
            "label": "Done",
            "terminal": True,
        },
        "disposition": "unverified",
        "retro": ".aitm/stories/000/1/retro/close.md",
        "retro_digest": "c" * 64,
        "confidence": 4,
        "author": {"kind": "agent", "harness": "aitm-cli", "session": "owner"},
        "delivery_digest": None,
        "proof_refs": [],
    }
    recovery_work = {
        "material": "tracked-git/v1",
        "repository": "code",
        "authority_store": "store",
        "authority_ref": "refs/heads/planning",
        "policy_ref": "refs/heads/trunk",
        "policy_snapshot": base,
        "binding": "binding",
        "holder_event": "holder-event",
        "implementation_ref": "refs/heads/feature",
        "work": work,
        "baseline": base,
        "target": {"repository": "code", "ref": "refs/heads/trunk"},
        "plan": {
            "event": "plan-accepted",
            "path": ".aitm/stories/000/1/plan/current.md",
            "raw_digest": "d" * 64,
            "canonical_digest": "e" * 64,
            "generation": 1,
        },
    }
    legacy = CloseReceipt.model_validate_json(dumps(prior))
    assert b"recovery_work" not in legacy.content
    held = CloseReceipt.model_validate_json(
        dumps(prior | {"recovery_work": recovery_work})
    )
    assert held.recovery_work.work.commit != held.recovery_work.baseline.commit
    assert CloseReceipt.model_validate_json(held.content) == held


def test_terminal_reader_holds_unpublished_planning_before_reading_blobs(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core import recovery_terminal
    from aitm_core.models.common import LocalOutcome

    repo = Mock()
    installation = SimpleNamespace(repository=repo)
    monkeypatch.setattr(recovery_terminal, "_planning_current", lambda *_: False)
    response = recovery_terminal.read_terminal_checkpoint(
        installation, checked=object(), snapshot=object(), story=1
    )
    assert response.outcome == LocalOutcome.UNAVAILABLE
    assert response.code == recovery_terminal.SOURCE_UNAVAILABLE
    repo.read_blobs.assert_not_called()


@pytest.mark.parametrize(
    "defect",
    [
        "missing-edge",
        "wrong-operation",
        "extra-guard",
        "prepare",
        "review-action",
        "wrong-destination",
        "legacy-alias",
        "ordinary-placement",
        "missing-ordinary-guard",
    ],
)
def test_malformed_or_misplaced_checkpoint_edge_is_not_admitted(defect):
    from pydantic import ValidationError

    from tests.unit.test_c91 import registry

    values = workflow()
    evidence = values["edges"][-1]
    review = next(state for state in values["states"] if state["id"] == "review")
    match defect:
        case "missing-edge":
            values["edges"].pop()
        case "wrong-operation":
            evidence["operation"] = "core.attempt.reopen"
        case "extra-guard":
            evidence["guards"].append(HOSTED_DELIVERY.candidate_guard)
        case "prepare":
            evidence["prepare"] = ["core.dev.prepare-binding"]
        case "review-action":
            review["action"] = ["core.backlog.project"]
        case "wrong-destination":
            values["lifecycle"]["reopen_evidence"] = "dev"
            evidence["to"] = "dev"
        case "legacy-alias":
            values["lifecycle"]["reopen_plan"] = "review"
        case "ordinary-placement":
            review["onExit"].append(CHECKPOINT)
        case "missing-ordinary-guard":
            review["onEnter"] = []
    try:
        profile = WorkflowProfile.model_validate(values)
    except ValidationError:
        assert defect == "wrong-destination"
    else:
        assert not validate_profile(profile, registry("enforce"), HOSTED_DELIVERY).valid


@pytest.fixture
def terminal_writer(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.evidence import CloseEvidence
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.events import EventActor
    from aitm_core.models.lifecycle import SigningAgent, WorkflowObservation
    from aitm_core.models.operations import EventAppend, OperationOwner
    from aitm_core.recovery_terminal import RecoveryPlanPin, RecoveryWorkPin
    from aitm_core.services import ServicePorts
    from aitm_core.store.backend import Snapshot

    profile = WorkflowProfile.model_validate(workflow())
    source = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id="review",
        label="Review",
    )
    destination = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id=profile.lifecycle.terminal,
        label="Done",
        terminal=True,
    )
    edge = next(row for row in profile.ordinary_edges if row.source == "review")
    source_baseline = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    work = SourceSnapshot(commit="d" * 40, tree="e" * 40)
    plan = RecoveryPlanPin(
        event="plan",
        path=".aitm/stories/000/1/plan/current.md",
        raw_digest="4" * 64,
        canonical_digest="5" * 64,
        generation=1,
    )
    pin = RecoveryWorkPin.model_validate(
        {
            "repository": "code",
            "authority_store": "store",
            "authority_ref": "refs/heads/planning",
            "policy_ref": "refs/heads/trunk",
            "policy_snapshot": source_baseline,
            "binding": "binding",
            "holder_event": "holder",
            "implementation_ref": "refs/heads/author",
            "work": work,
            "baseline": source_baseline,
            "target": {"repository": "code", "ref": "refs/heads/trunk"},
            "plan": plan,
        }
    )
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session="owner"),
        binding=pin.binding,
        generation=2,
    )
    retro = signoff.RetroInput(
        story=1,
        path=".aitm/stories/000/1/retro/close.md",
        content=b"# Retrospective\n\nRecovered proof is pending.\n",
        confidence=4,
        by=SigningAgent(kind="agent", harness="aitm-cli", session="owner"),
        advisory_unverified=True,
    )
    repo = Mock(scoped_tree_path_names=Mock(return_value=()))
    repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(paths)
    lease = NS(identity=pin.binding, session="owner")
    authority = NS(
        story=1,
        session="owner",
        workspace=NS(installation=object(), lock=nullcontext),
        require=Mock(return_value=lease),
        owner=owner,
        ports=ServicePorts(),
    )
    attempt = NS(
        started=NS(attempt="attempt"),
        generation=2,
        clock_mode="review-stopped",
        closed=False,
        executions={},
    )
    view = NS(
        story=1,
        life=NS(workflow_state=source, kind="story", estimates={}),
        attempt=attempt,
        state=NS(domains={}),
        snapshot=Snapshot("store", "a" * 40, "b" * 40),
        policy=NS(
            source=NS(digest="0" * 64), config=NS(enforcement=NS(mode="advisory"))
        ),
        authority=authority,
        binding=lease,
        repo=repo,
        raw=b"parent journal\n",
    )
    monkeypatch.setattr(signoff, "_load", Mock(return_value=view))
    monkeypatch.setattr(signoff, "load_profile", lambda _: profile)
    monkeypatch.setattr(signoff, "_workflow", lambda _: (profile, edge, destination))
    monkeypatch.setattr(signoff, "inspect_close_evidence", lambda _: CloseEvidence())
    guards_read = Mock(return_value=())
    monkeypatch.setattr(signoff, "_guards", guards_read)
    monkeypatch.setattr(signoff, "_related", lambda *_: (None, (), ()))
    monkeypatch.setattr(signoff, "_stop_rows", lambda *_: [])
    monkeypatch.setattr(
        signoff,
        "_append",
        lambda *_args, **_kw: EventAppend(story=1, records=(b"terminal",)),
    )
    monkeypatch.setattr(
        signoff,
        "engagement",
        lambda *_args, **_kw: NS(measured_millis=1, unknown=False),
    )
    return view, retro, pin, guards_read


@pytest.mark.parametrize(
    ("condition", "expected", "pinned"),
    [
        ("exact", "completed", True),
        ("source moved", "conflict", True),
        ("retro moved", "conflict", True),
        ("lease lost", "conflict", True),
        ("read-set race", "conflict", True),
        ("planning race", "conflict", True),
        ("absent initial", "completed", False),
        ("additional guard", "completed", False),
    ],
)
def test_atomic_c42_checkpoint_reobservation_and_single_result(
    terminal_writer,
    monkeypatch,
    condition,
    expected,
    pinned,
):
    from dataclasses import replace
    from hashlib import sha256
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.models.common import LocalOutcome
    from aitm_core.models.operations import (
        AuthorityOrigin,
        BlobWrite,
        EventAppend,
        FinalizationIntent,
        ReadExpectation,
        RelatedWriteSet,
        WriteAuthorization,
        story_event_path,
    )
    from aitm_core.recovery_terminal import SOURCE_CHANGED
    from aitm_core.store.memory_backend import MemoryBackend

    view, retro, pin, guards_read = terminal_writer
    plan_bytes = b"accepted plan"
    pin = pin.model_copy(
        update={
            "plan": pin.plan.model_copy(
                update={"raw_digest": sha256(plan_bytes).hexdigest()}
            )
        }
    )
    view.raw = b""
    journal = story_event_path(view.story)

    def note(operation, actor):
        return dumps(
            {
                "v": 1,
                "id": f"{operation}:note",
                "ts": "2026-12-09T12:00:00Z",
                "type": "fixture.note.appended",
                "story": view.story,
                "actor": actor.model_dump(exclude_none=True),
                "operation_id": operation,
                "sequence": 1,
                "prior_log_digest": sha256(b"").hexdigest(),
                "data": {},
            }
        ).encode()

    # Isolate the real writer and backend from lifecycle fixture setup while
    # keeping the proposed journal append valid if authorization allows it.
    monkeypatch.setattr(
        signoff,
        "_append",
        lambda context, *_args, **_kwargs: EventAppend(
            story=view.story, records=(note(context.operation, context.owner.actor),)
        ),
    )
    observations = Mock(
        side_effect=[
            None if condition == "absent initial" else pin,
            None if condition == "source moved" else pin,
        ]
    )
    if condition == "additional guard":
        guards_read.return_value = (ReadExpectation(path="extra", digest=None),)
    if condition == "lease lost":
        view.authority.require.side_effect = signoff.BindingConflict("holder lost")
    monkeypatch.setattr(signoff, "observe_terminal_work", observations)
    monkeypatch.setattr(
        signoff,
        "read_stable_workspace",
        lambda *_: (
            b"changed retro" if condition == "retro moved" else retro.content,
            False,
        ),
    )
    calls = []

    def mutate(_, operation, snapshot, *, ports):
        calls.append(operation)
        receipt = signoff.CloseReceipt.model_validate_json(operation.intent.payload)
        receipt_path = signoff._close_path(view.story, operation.operation_id)
        assert receipt.recovery_work == (pin if pinned else None)
        if pinned:
            assert tuple(read.path for read in operation.change.read_set) == (
                story_event_path(view.story),
                retro.path,
                signoff._close_path(view.story, operation.operation_id),
                pin.plan.path,
            )
        decisions = []
        race_path = ".aitm/unrelated"
        race_reads = (ReadExpectation(path=race_path, digest=None),)

        def authorize(owner, change):
            if change != operation.change:
                return WriteAuthorization(
                    allowed=True, origin=AuthorityOrigin.REGISTERED
                )
            decision = ports.write_authorization(owner, change)
            decisions.append(decision)
            if condition == "planning race":
                # A different allowed operation moves planning during the real backend's CAS.
                race = operation.model_copy(
                    update={
                        "operation_id": "unrelated",
                        "intent": FinalizationIntent(
                            kind="metadata",
                            version=1,
                            related_preconditions=race_reads,
                            payload=b"",
                        ),
                        "change": RelatedWriteSet(
                            read_set=race_reads,
                            writes=(BlobWrite(path=race_path, content=b"changed"),),
                        ),
                    }
                )
                assert (
                    backend.transact(race, original).command.local
                    == LocalOutcome.COMPLETED
                )
            return decision

        files = {journal: view.raw, pin.plan.path: plan_bytes}
        if condition == "read-set race":
            files[journal] = note("other-note", operation.owner.actor) + b"\n"
        backend = MemoryBackend(
            files, ports=replace(ports, write_authorization=authorize)
        )
        original = backend.snapshot()
        backend_result = backend.transact(operation, original)
        after = backend.snapshot()
        retained = backend.read(after, (journal, retro.path, receipt_path))
        if expected == "completed":
            assert retained == {
                journal: note(operation.operation_id, operation.owner.actor) + b"\n",
                retro.path: retro.content,
                receipt_path: receipt.content,
            }
            assert len(decisions) == 1 and decisions[0].allowed is True
            return backend_result

        assert retained == {
            journal: files[journal],
            retro.path: None,
            receipt_path: None,
        }
        if condition == "planning race":
            assert after != original
            assert backend.read(after, (race_path,)) == {race_path: b"changed"}
            assert len(decisions) == 1 and decisions[0].allowed is True
        elif condition == "read-set race":
            assert after == original
            assert not decisions
        else:
            assert after == original
            assert len(decisions) == 1 and decisions[0].allowed is False
            assert backend_result.authorization == decisions[0]
            assert backend_result.command.local == LocalOutcome.REFUSED
            assert backend_result.reason == SOURCE_CHANGED
        return backend_result

    monkeypatch.setattr(signoff, "mutate", mutate)
    result = signoff.signoff(view.authority, retro)
    # Once the request proposes a checkpoint, a conflict must not reload and close
    # without that checkpoint.
    assert len(calls) == 1
    assert result.command.local.value == expected
    if condition in {"read-set race", "planning race"}:
        reason = (
            "read-set-changed" if condition == "read-set race" else "snapshot-changed"
        )
        assert result.reason == reason
        assert result.command.evidence == (reason,)
    elif expected == "conflict":
        assert result.reason == SOURCE_CHANGED
        assert SOURCE_CHANGED in result.command.evidence


@pytest.mark.parametrize("fault", [None, "missing-checkpoint", "foreign-receipt"])
def test_original_c42_replay_requalifies_pinned_checkpoint(
    terminal_writer, monkeypatch, fault
):
    from collections import defaultdict
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.models.operations import EventAppend
    from aitm_core.recovery_terminal import TerminalCheckpoint
    from aitm_core.rules.trips import _stop_rows
    from aitm_core.store.backend import OperationResult

    view, retro, pin, _ = terminal_writer
    view.attempt.used_millis = 123
    view.publication = PublicationOutcome.NOT_APPLICABLE
    view.checked = object()
    monkeypatch.setattr(signoff, "observe_terminal_work", lambda *_: pin)
    monkeypatch.setattr(
        signoff, "read_stable_workspace", lambda *_: (retro.content, False)
    )
    monkeypatch.setattr(signoff, "_stop_rows", _stop_rows)
    captured = defaultdict(dict)

    def append(context, _state, _raw, rows, **_):
        for seq, (kind, value, name) in enumerate(rows, 1):
            key = name.encode()
            captured["events"][key] = NS(
                operation_id=context.operation,
                type=kind,
                sequence=seq,
                id=f"{context.operation}:{name}",
                data=value.model_dump(mode="json", by_alias=True),
            )
        return EventAppend(story=1, records=tuple(captured["events"]))

    def mutate(_, operation, snapshot, *, ports):
        assert ports.write_authorization(operation.owner, operation.change).allowed
        captured["files"].update(
            (row.path, row.content) for row in operation.change.writes
        )
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.COMPLETED,
            ),
            snapshot,
        )

    monkeypatch.setattr(signoff, "_append", append)
    monkeypatch.setattr(signoff, "mutate", mutate)
    original = signoff.signoff(view.authority, retro)
    identity = original.command.operation_id
    receipt = signoff.CloseReceipt.model_validate_json(
        captured["files"][signoff._close_path(view.story, identity)]
    )
    view.raw = b"\n".join(captured["events"]) + b"\n"
    view.life.workflow_state = receipt.workflow
    view.life.transitions = [NS(disposition="unverified")]
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: captured["files"][path] for path in paths
    }
    monkeypatch.setattr(
        signoff, "validate_envelope", lambda raw: captured["events"][raw.strip()]
    )
    replay = Mock(spec=TerminalCheckpoint)
    other = receipt.model_copy(update={"confidence": 2}) if fault else receipt
    replay.receipt = other
    read_back = Mock(return_value=None if fault == "missing-checkpoint" else replay)
    monkeypatch.setattr(signoff, "read_terminal_checkpoint", read_back)
    if fault:
        with pytest.raises(signoff.SignoffRefused, match="terminal work checkpoint"):
            signoff.signoff(view.authority, retro)
    else:
        answer = signoff.signoff(view.authority, retro)
        assert answer.command.operation_id == identity
        assert answer.command.local == LocalOutcome.COMPLETED
    read_back.assert_called_once_with(
        view.authority.workspace.installation,
        checked=view.checked,
        snapshot=view.snapshot,
        story=view.story,
    )


@pytest.mark.parametrize(
    ("fault", "outcome", "code"),
    [
        (None, "completed", None),
        ("new Plan acceptance", "refused", "recovery-terminal-checkpoint-mismatch"),
        ("same-tree new ref", "refused", "recovery-terminal-source-changed"),
        ("missing ref", "unavailable", "recovery-original-source-unavailable"),
        ("prior reopen", "refused", "recovery-terminal-checkpoint-mismatch"),
    ],
)
def test_live_terminal_basis_revalidates_the_current_plan_and_literal_head(
    terminal_writer,
    monkeypatch,
    fault,
    outcome,
    code,
):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import recovery_terminal as recovery
    from aitm_core.models.lifecycle import LifecycleState, WorkflowObservation
    from aitm_core.store.objects import GitCommandError

    _, _, pin, _ = terminal_writer
    profile = WorkflowProfile.model_validate(workflow())
    terminal = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id=profile.lifecycle.terminal,
        label="Done",
        terminal=True,
    )
    checkpoint = Mock(spec=recovery.TerminalCheckpoint)
    checkpoint.pin = pin
    checkpoint.receipt = NS(
        attempt="attempt", generation=2, policy="a" * 64, workflow=terminal
    )
    checkpoint.session_end = NS(sequence=9)
    life = Mock(spec=LifecycleState)
    life.workflow_state, life.delivery_target = terminal, pin.target
    life.kind = "story"
    attempt = NS(
        started=NS(attempt="attempt"),
        closed=True,
        clock_mode="terminal-closed",
        generation=2,
        binding=pin.binding,
        recovery=object() if fault == "prior reopen" else None,
        closures=(NS(disposition="unverified"),),
    )
    repository = Mock()
    repository.require_direct_ref.side_effect = {
        pin.implementation_ref: "f" * 40
        if fault == "same-tree new ref"
        else pin.work.commit,
        pin.policy_ref: pin.policy_snapshot.commit,
    }.__getitem__
    if fault == "missing ref":
        repository.require_direct_ref.side_effect = GitCommandError(
            "show-ref", b"missing"
        )
    repository.read_tree.return_value = NS(tree=pin.work.tree)
    checked = NS(
        policy=NS(source=NS(digest="a" * 64), revision=pin.policy_snapshot.commit)
    )
    installation = NS(repository=repository)
    monkeypatch.setattr(
        recovery, "read_terminal_checkpoint", lambda *_a, **_kw: checkpoint
    )
    monkeypatch.setattr(recovery, "_regular", lambda *_: b"journal\n")
    monkeypatch.setattr(recovery, "fold", lambda *_: NS(domains={"lifecycle": life}))
    monkeypatch.setattr(recovery, "current_attempt", lambda _: attempt)
    monkeypatch.setattr(recovery, "local_code", lambda *_: True)
    monkeypatch.setattr(recovery, "load_profile", lambda _: profile)
    monkeypatch.setattr(recovery, "implementation_binding_hold", lambda _: None)
    monkeypatch.setattr(recovery, "unresolved_rework_custody", lambda *_: None)
    monkeypatch.setattr(recovery, "_pending_authority", lambda _: False)
    monkeypatch.setattr(recovery, "_events", lambda _: ())
    monkeypatch.setattr(
        recovery,
        "_plan_pin",
        lambda *_: (
            pin.plan.model_copy(update={"event": "different"})
            if fault == "new Plan acceptance"
            else pin.plan
        ),
    )
    answer = recovery.qualify_terminal_recovery(
        installation,
        checked=checked,
        snapshot=NS(tree="planning"),
        story=1,
    )
    if outcome == "completed":
        assert isinstance(answer, recovery.TerminalRecoveryBasis)
        assert (
            answer.checkpoint == checkpoint
            and answer.edge.operation == HOSTED_DELIVERY.reopen
        )
    else:
        assert isinstance(answer, recovery.TerminalRecoveryHold)
        assert (answer.outcome.value, answer.code) == (outcome, code)
