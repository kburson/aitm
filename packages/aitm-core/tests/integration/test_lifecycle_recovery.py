"""Qualify the installed Core lifecycle recovery on exact Git readbacks."""

from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from json import dumps, loads
from os import devnull
from pathlib import Path
from subprocess import check_output
from typing import Literal

import pytest

from aitm_core.cli.read import ReadResult
from aitm_core.delivery.recovery import RecoveryCloseoutHistory, read_recovery_closeouts
from aitm_core.events import core_reducers, fold
from aitm_core.ext.directives import DirectiveContent, DirectiveStatus
from aitm_core.models.attempts import ClockChanged, ExecutionRecorded
from aitm_core.models.binding import Binding
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.evidence import GuardEvaluated, ReviewActivated, ReviewRecorded
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import SourceReviewRecord
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.local_candidate import qualify_local_candidate
from tests.integration import test_core_walk as authored_producer
from tests.integration import test_explain_directives as directives
from tests.integration import test_provisional_implementation as adoption
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c61 import (
    CLOCK,
    PLANNING,
    TARGET,
    RecoveryWalk,
    _added,
    _claim,
    _clocks,
    _coords,
    _deliver,
    _original,
    _reconcile,
    _refuse_scope,
    _rows,
    cli,
)
from tests.integration.test_core_walk import (
    CANDIDATE,
    FixturePolicy,
    LocalWalk,
    _isolated_git,
)
from tests.integration.test_provisional_plan import _start_and_clock


class _ApprovedPlanWalk(LocalWalk):
    def command(self, *args, **kwargs):
        result = super().command(*args, **kwargs)
        if args[:2] == ("plan", "accept"):
            self.accepted_plan_operation = result["operation_id"]
        if args[0] == "jit":
            self.jit_operation = result["operation_id"]
        return result

    def promote(self, destination, binding):
        if destination != "dev":
            super().promote(destination, binding)


def _authored_plan_recovery(walk, monkeypatch):
    holder = walk.pickup()
    command = ("promote", walk.story, "--target", "dev", *_coords(holder))
    old, prior, plan = walk.published()
    lifecycle = plan.domains["lifecycle"]
    assert lifecycle.workflow_state.state_id == "plan" and current_attempt(plan) is None
    refs = walk.code_refs()
    doc = walk.root / walk.plan
    exact = doc.read_bytes()
    assert walk.blob(old, walk.plan) == exact
    accepted_digest = sha256(exact).hexdigest()
    assert lifecycle.accepted_documents["plan"].raw_digest == accepted_digest
    approved = checkpoint(
        "approved-plan",
        walk.repo,
        walk.story,
        {"plan-accept": walk.accepted_plan_operation, "jit": walk.jit_operation},
        snapshot=old,
        observations={"state": "plan", "accepted-plan-digest": accepted_digest},
    )
    local = exact + b"\nThe author edited the originally accepted Plan.\n"
    doc.write_bytes(local)
    response, status = cli(walk.root, *command)
    stale = CommandResult.model_validate(response)
    assert (stale.local, status) == ("unavailable", stale.exit_code)
    assert any(line.startswith("local-pickup-plan-stale.") for line in stale.evidence)
    tip, raw, state = walk.published()
    assert tip.revision != old.revision and raw == prior and walk.code_refs() == refs
    assert state.domains["lifecycle"] == lifecycle and current_attempt(state) is None
    assert walk.blob(tip, walk.plan) == doc.read_bytes() == local
    (sync,) = (
        line.removeprefix("Completed transition prerequisite operation ").removesuffix(
            "."
        )
        for line in stale.evidence
        if line.startswith("Completed transition prerequisite operation ")
    )
    receipt = _Record.model_validate_json(walk.blob(tip, _record_path(sync)))
    assert sync != stale.operation_id and receipt.base == old.revision
    assert (receipt.command.operation_id, receipt.command.local) == (sync, "completed")
    current = Workspace(walk.installation).require(
        holder.scope, holder.identity, holder.generation, holder.session
    )
    (selected,) = (bound for bound in current.paths if bound.path == walk.plan)
    synced_digest = sha256(local).hexdigest()
    assert (selected.digest, selected.revision) == (synced_digest, tip.revision)
    synchronized = checkpoint(
        "authored-sync-held",
        walk.repo,
        walk.story,
        {"authored-sync": sync, "held-promote": stale.operation_id},
        snapshot=tip,
        observations={
            "state": "plan",
            "local": stale.local,
            "reason": "local-pickup-plan-stale",
            "repinned-plan-digest": selected.digest,
            "repinned-plan-revision": selected.revision,
        },
    )

    peer = exact + b"\nThe other author edited planning first.\n"
    with monkeypatch.context() as peer_author:
        peer_author.setenv("GIT_AUTHOR_NAME", "C68 distinct planning author")
        peer_author.setenv("GIT_AUTHOR_EMAIL", "planning-peer@example.invalid")
        competing = walk.repo.create_commit(
            tip, {walk.plan: peer}, "Isolated concurrent Plan edit"
        )
    author = git(walk.root, "show", "-s", "--format=%ae", competing.revision)
    assert author == "planning-peer@example.invalid"
    assert author != git(walk.root, "show", "-s", "--format=%ae", tip.revision)
    assert walk.repo.compare_and_swap(competing.revision, tip.revision)
    other_local = exact + b"\nA second local edit differs from the peer Plan.\n"
    doc.write_bytes(other_local)
    response, status = cli(walk.root, *command)
    conflict = CommandResult.model_validate(response)
    assert (conflict.local, status) == ("conflict", conflict.exit_code)
    assert conflict.evidence == ("Authored bases changed. Preserved both bodies.",)
    assert conflict.recovery and conflict.operation_id != stale.operation_id
    export = Path(conflict.recovery)
    assert (
        (export / "local" / walk.plan).read_bytes() == doc.read_bytes() == other_local
    )
    assert (
        (export / "shared" / walk.plan).read_bytes()
        == walk.blob(competing, walk.plan)
        == peer
    )
    digests = {
        "local": sha256(other_local).hexdigest(),
        "shared": sha256(peer).hexdigest(),
    }
    assert loads((export / "receipt.json").read_bytes()) == {
        "binding": holder.identity,
        "generation": holder.generation,
        "paths": {walk.plan: digests},
    }
    assert walk.published()[:2] == (competing, prior) and walk.code_refs() == refs
    preserved = checkpoint(
        "authored-conflict",
        walk.repo,
        walk.story,
        {"conflicting-promote": conflict.operation_id},
        snapshot=competing,
        observations={
            "local": conflict.local,
            "diagnostic": conflict.evidence[0],
            "peer-author": author,
            "export-digests": digests,
        },
    )
    return approved, synchronized, preserved


class _ObservedReviewWalk(LocalWalk):
    def __init__(self, fixture, scratch):
        self.observations = []
        super().__init__(fixture, scratch)

    def promote(self, destination, binding):
        if destination not in {"dev", "review"}:
            super().promote(destination, binding)
            return
        before = self.published()[1]
        super().promote(destination, binding)
        tip, raw, state = self.published()
        events = _added(before, raw)
        (entered,) = (row for row in events if row["type"] == "core.state.changed")
        assert state.domains["lifecycle"].workflow_state.state_id == destination
        assert current_attempt(state).clock_mode == "active"
        if destination == "dev":
            self.observations.append(
                checkpoint(
                    "develop",
                    self.repo,
                    self.story,
                    {"promote-dev": entered["operation_id"]},
                    snapshot=tip,
                    observations={"state": destination, "clock": "active"},
                )
            )
        else:
            assert _clocks(before) == _clocks(raw)
            guards = [
                (row, GuardEvaluated.model_validate_json(dumps(row["data"])))
                for row in events
                if row["type"] == "core.guard.evaluated"
            ]
            assert [
                (guard.slot, guard.guard, guard.ok, guard.code) for _, guard in guards
            ] == [
                (slot, CANDIDATE, True, "exact-local-candidate-verification-current")
                for slot in ("onExit", "onEnter")
            ]
            operation = entered["operation_id"]
            for row, guard in guards:
                assert row["operation_id"] == guard.operation == operation
                assert guard.source_commits == self.managed_basis.source_commits
            (_, exit_guard), (_, entry_guard) = guards
            assert exit_guard.local_candidate_admission is None
            admission = entry_guard.local_candidate_admission
            assert admission is not None and admission == self.managed_basis.admission

            intake, recorded = self.review_intake
            capsule = read_capsule(
                self.blob(tip, capsule_path(self.story, recorded.review_id)),
                recorded,
                story=self.story,
            )
            assert capsule.execution_proof == admission.execution_proof
            self.observations.append(
                checkpoint(
                    "review-entry",
                    self.repo,
                    self.story,
                    {
                        "promote-review": operation,
                        "review-intake": intake["operation_id"],
                    },
                    snapshot=tip,
                    observations={
                        "state": destination,
                        "clock": "active",
                        "guards": [
                            {
                                "event-id": row["id"],
                                "slot": guard.slot,
                                "guard": guard.guard,
                                "ok": guard.ok,
                                "code": guard.code,
                            }
                            for row, guard in guards
                        ],
                        "local-candidate-admission": admission.model_dump(mode="json"),
                        "recorded-event": intake["id"],
                        "capsule-digest": capsule.digest,
                        "review-record-digest": sha256(capsule.record).hexdigest(),
                        "review-response-digests": {
                            name: sha256(body).hexdigest()
                            for name, body in capsule.files.items()
                        },
                    },
                )
            )

    def _pin_managed_basis(self, binding, receipt, tip, raw):
        live = Workspace(self.installation).require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        self.managed_basis = qualify_local_candidate(
            self.installation,
            binding=live,
            checked=preflight_policy(self.installation),
            snapshot=tip,
            raw=raw,
        )
        admission = self.managed_basis.admission
        assert admission.candidate.source == receipt.source
        assert admission.candidate.capture_manifest == receipt.capture_manifest
        assert admission.execution_proof == receipt.proof

    def managed(self, binding):
        before = self.published()[1]
        path, receipt = super().managed(binding)
        tip, raw, state = self.published()
        assert state.domains["lifecycle"].workflow_state.state_id == "dev"
        assert current_attempt(state).clock_mode == "active" and _clocks(
            before
        ) == _clocks(raw)
        ((row, execution),) = (
            (row, execution)
            for row in _added(before, raw)
            if row["type"] == "core.execution.recorded"
            and (execution := ExecutionRecorded.model_validate(row["data"])).phase
            == "finished"
        )
        assert execution.candidate is not None
        assert (execution.candidate.source, execution.candidate.capture_manifest) == (
            receipt.source,
            receipt.capture_manifest,
        )
        assert (execution.outcome, execution.proof) == ("passed", receipt.proof)
        self._pin_managed_basis(binding, receipt, tip, raw)
        self.observations.append(
            checkpoint(
                "managed-verification",
                self.repo,
                self.story,
                {"managed-test": row["operation_id"]},
                snapshot=tip,
                observations={
                    "state": "dev",
                    "clock": "active",
                    "execution-proof": receipt.proof,
                    "capture-manifest": receipt.capture_manifest,
                },
            )
        )
        return path, receipt

    def review(self, name, binding, source, implementers):
        before = self.published()[1]
        result = super().review(name, binding, source, implementers)
        tip, raw, state = self.published()
        (row,) = _added(before, raw)
        assert row["type"] == "core.review.recorded"
        recorded = ReviewRecorded.model_validate_json(dumps(row["data"]))
        assert recorded.verdict == "pass" and recorded.review_id == name
        assert (recorded.source.commit, recorded.source.tree) == (
            source.head,
            source.tree,
        )
        episode = read_capsule(
            self.blob(tip, capsule_path(self.story, name)), recorded, story=self.story
        )
        record = SourceReviewRecord.model_validate_json(episode.record)
        assert (
            record.source == source
            and record.reviewer.participant not in record.implementations
        )
        assert record.reviewer.participant.session == name
        assert record.source == self.managed_basis.source
        assert episode.execution_proof == self.managed_basis.admission.execution_proof
        self.review_intake = (row, recorded)
        assert state.domains["lifecycle"].workflow_state.state_id == "dev"
        assert current_attempt(state).clock_mode == "active" and _clocks(
            before
        ) == _clocks(raw)
        self.observations.append(
            checkpoint(
                "early-approval",
                self.repo,
                self.story,
                {
                    "review-pass": result["operation_id"],
                    "review-intake": row["operation_id"],
                },
                snapshot=tip,
                observations={
                    "state": "dev",
                    "clock": "active",
                    "review-id": name,
                    "recorded-event": row["id"],
                    "capsule-digest": recorded.capsule_digest,
                },
            )
        )
        return result


def _late_review_activation(walk, monkeypatch):
    holder = walk.pickup()
    source = walk.work(holder)
    refs = walk.code_refs()
    reconciled = []

    def observe_reconcile(root, *args):
        assert root == walk.root and args == (
            "evidence",
            "reconcile",
            walk.story,
            *_coords(holder),
        )
        before = walk.published()
        response, status = cli(root, *args)
        held = CommandResult.model_validate(response)
        assert (held.local, status) == ("unavailable", held.exit_code)
        assert "verified-delivery-required" in held.evidence
        after = walk.published()
        assert after[2].domains["lifecycle"].workflow_state.state_id == "review"
        assert (
            current_attempt(after[2]).clock_mode == "review-stopped"
            and walk.code_refs() == refs
        )
        if not reconciled:
            assert current_attempt(before[2]).clock_mode == "active"
            active_envelope, clock_envelope = _added(before[1], after[1])
            assert (active_envelope["type"], clock_envelope["type"]) == (
                "core.review.activated",
                CLOCK,
            )
            active = ReviewActivated.model_validate_json(dumps(active_envelope["data"]))
            stop = ClockChanged.model_validate_json(dumps(clock_envelope["data"]))
            operation = active_envelope["operation_id"]
            assert clock_envelope["operation_id"] == operation
            assert active.source == source and active.review_id == "c49-peer"
            assert (stop.from_mode, stop.to_mode, stop.cause_event_id) == (
                "active",
                "review-stopped",
                active_envelope["id"],
            )
            reconciled.append((held, after[:2], active_envelope))
            walk.observations.append(
                checkpoint(
                    "review-activation",
                    walk.repo,
                    walk.story,
                    {
                        "activation-and-clock-stop": operation,
                        "held-reconcile": held.operation_id,
                    },
                    snapshot=after[0],
                    observations={
                        "local": held.local,
                        "reason": "verified-delivery-required",
                        "clock": stop.to_mode,
                        "activation-event": stop.cause_event_id,
                        "clock-stop-event": clock_envelope["id"],
                    },
                )
            )
        else:
            original, pinned, _ = reconciled[0]
            assert (
                held.evidence == original.evidence and before[:2] == after[:2] == pinned
            )
            reconciled.append((held, after[:2], None))
            walk.observations.append(
                checkpoint(
                    "review-activation-replay",
                    walk.repo,
                    walk.story,
                    {"held-reconcile-replay": held.operation_id},
                    snapshot=after[0],
                    observations={
                        "local": held.local,
                        "reason": "verified-delivery-required",
                        "added-rows": 0,
                    },
                )
            )
        return response, status

    # Observe the existing witness at its command boundary. Both calls execute the installed CLI.
    with monkeypatch.context() as observed:
        observed.setattr(authored_producer, "cli", observe_reconcile)
        receipt, activation = authored_producer._verified_review(walk, holder, source)
    assert len(reconciled) == 2 and activation == reconciled[0][2]
    assert receipt.source == source
    return tuple(walk.observations)


def _qualify_authored(scratch, monkeypatch, policy_inputs):
    _isolated_git(monkeypatch)
    fixture = FixturePolicy("default", Path(policy_inputs[1]))
    authored = scratch / "authored-plan"
    activation = scratch / "late-activation"
    authored.mkdir()
    activation.mkdir()
    return (
        *_authored_plan_recovery(_ApprovedPlanWalk(fixture, authored), monkeypatch),
        *_late_review_activation(_ObservedReviewWalk(fixture, activation), monkeypatch),
    )


def _provisional_git_blob(root, revision, path):
    return check_output(("git", "-C", str(root), "show", f"{revision}:{path}"))


def _adoption_command(scratch, label):
    record = loads((scratch / f"{label}.json").read_bytes())
    return record["exit"], CommandResult.model_validate(record["result"])


def _qualify_provisional(scratch, monkeypatch, policy_inputs):
    adopt = scratch / "adoption"
    adopt.mkdir()
    adoption.test_provisional_implementation_adoption(adopt, monkeypatch, policy_inputs)

    proof = loads((adopt / "adoption-proof.json").read_bytes())
    root = adopt / "work"
    story = proof["story"]
    journal = story_event_path(story)
    installation, _ = _active_installation(Repository(root, PLANNING))
    repo = installation.repository
    accepted, reserved, reconciled = (
        repo.read_tree(proof[step]["commit"])
        for step in ("accepted", "reserved", "reconciled")
    )
    assert repo.tip() == reconciled
    assert git(root, "rev-parse", f"{reserved.revision}^") == accepted.revision
    assert git(root, "rev-parse", f"{reconciled.revision}^") == reserved.revision
    assert adoption._code_refs(root) == tuple(proof["code_refs"])
    holder = Binding.model_validate(proof["holder"])
    assert holder.branch == proof["branch"]
    assert holder.source.model_dump(mode="json") == proof["source"]
    assert (
        git(root, "rev-parse", holder.branch),
        git(root, "rev-parse", f"{holder.branch}^{{tree}}"),
    ) == (holder.source.commit, holder.source.tree)
    assert git(root, "symbolic-ref", "HEAD") == TARGET

    plan_path = proof["accepted"]["plan"]["path"]
    original = None
    observations = {}
    for step, snapshot in (
        ("accepted", accepted),
        ("reserved", reserved),
        ("reconciled", reconciled),
    ):
        assert snapshot.tree == proof[step]["tree"]
        log = _provisional_git_blob(root, snapshot.revision, journal)
        plan = _provisional_git_blob(root, snapshot.revision, plan_path)
        assert sha256(plan).hexdigest() == proof["accepted"]["plan"]["raw_digest"]
        state = fold(log.splitlines(keepends=True), core_reducers())
        attempt = current_attempt(state)
        start_bytes, clock_bytes = _start_and_clock(log)
        assert _rows(start_bytes + clock_bytes) == [proof["start"], proof["clock"]]
        assert attempt.started.provisional and attempt.clock_mode == "active"
        assert proof["clock"]["data"]["cause_event_id"] == proof["start"]["id"]
        continuity = (start_bytes, clock_bytes, attempt.started, attempt.used_millis)
        if original is None:
            original = continuity
            accepted_log = log
        assert continuity == original
        assert attempt.allowance_millis == attempt.started.allowance_millis
        participants = implementation_participants(
            state,
            attempt,
            holder.generation,
            authority_store=installation.store.store_uuid,
        )
        observations[step] = {
            "attempt": attempt.started.attempt,
            "generation": attempt.generation,
            "start_event": proof["start"]["id"],
            "start_bytes_sha256": sha256(start_bytes).hexdigest(),
            "clock_event": proof["clock"]["id"],
            "clock_bytes_sha256": sha256(clock_bytes).hexdigest(),
            "clock_mode": attempt.clock_mode,
            "allowance_millis": attempt.allowance_millis,
            "used_millis": attempt.used_millis,
            "binding": attempt.binding,
            "source": attempt.source.model_dump(mode="json")
            if attempt.source
            else None,
        }
        if step == "reconciled":
            observations[step]["participant"] = proof["participant"]
            assert (attempt.binding, attempt.generation, attempt.source) == (
                holder.identity,
                holder.generation,
                holder.source,
            )
            (participant,) = participants
            assert (
                participant.namespace,
                participant.session,
                participant.provider,
            ) == (adoption.NAMESPACE, holder.session, adoption.PROVIDER)
            assert proof["participant"] == {
                "namespace": participant.namespace,
                "session": participant.session,
                "provider": participant.provider,
            }
        else:
            assert attempt.binding is attempt.source is attempt.reconciliation is None
            assert attempt.generation == attempt.started.generation
            assert participants is None
            if step == "reserved":
                reserved_log = log

    assert sha256(log).hexdigest() == proof["journal_sha256"]
    (plan_event,) = [
        row
        for row in _rows(accepted_log)
        if row["type"] == "core.doc.accepted" and row["data"]["role"] == "plan"
    ]
    (reservation,) = _added(accepted_log, reserved_log)
    (attachment,) = _added(reserved_log, log)
    assert reservation == proof["reserved"]["event"]
    assert attachment == proof["reconciled"]["event"]
    assert (reservation["type"], attachment["type"]) == (
        "core.session.started",
        "core.attempt.reconciled",
    )
    accept_id, reservation_id, reconcile_id = (
        event["operation_id"] for event in (plan_event, reservation, attachment)
    )
    bind_id = holder.identity
    assert len({accept_id, reservation_id, bind_id, reconcile_id}) == 4
    for snapshot, operation in (
        (accepted, accept_id),
        (reserved, reservation_id),
        (reconciled, reconcile_id),
    ):
        path = _record_path(operation)
        receipt = _provisional_git_blob(root, snapshot.revision, path)
        assert _Record.model_validate_json(receipt).command.operation_id == operation
        assert _provisional_git_blob(root, reconciled.revision, path) == receipt
    for label, operation in (
        ("adopt", bind_id),
        ("bind-retry", bind_id),
        ("reconciled", reconcile_id),
        ("reconcile-retry", reconcile_id),
    ):
        status, result = _adoption_command(adopt, label)
        assert (status, result.local, result.operation_id) == (
            0,
            LocalOutcome.COMPLETED,
            operation,
        ), label
        if operation == bind_id:
            assert Binding.model_validate_json(result.evidence[0]) == holder

    refused = {}
    for label, outcome, diagnostic in (
        ("unrelated-sync", LocalOutcome.REFUSED, "provisional-implementation-pending"),
        (
            "unrelated-test-prepare",
            LocalOutcome.UNAVAILABLE,
            "preparation-unavailable: Capture requires the exact bound branch and source lineage.",
        ),
    ):
        status, result = _adoption_command(adopt, label)
        assert (status, result.local) == (result.exit_code, outcome)
        assert diagnostic in result.evidence
        refused[label] = result.operation_id
        observations["reserved"][label] = result.model_dump(mode="json")

    with monkeypatch.context() as isolated:
        explain = _qualify_dev_directive(scratch / "directive", isolated, policy_inputs)
    return (
        checkpoint(
            "accepted Plan",
            repo,
            story,
            {"plan acceptance": accept_id},
            snapshot=accepted,
            observations=observations["accepted"],
        ),
        checkpoint(
            "reserved holder",
            repo,
            story,
            {"bind": bind_id, "reservation": reservation_id, **refused},
            snapshot=reserved,
            observations=observations["reserved"],
        ),
        checkpoint(
            "reconciled and replayed",
            repo,
            story,
            {
                "reconcile": reconcile_id,
                "bind replay": bind_id,
                "reconcile replay": reconcile_id,
            },
            snapshot=reconciled,
            observations=observations["reconciled"],
        ),
        explain,
    )


def _qualify_dev_directive(scratch, monkeypatch, policy_inputs):
    scratch.mkdir()
    case = directives.prepare_directive_story(scratch, monkeypatch, policy_inputs)
    plan = case.repo.tip()
    promoted = case.promote("dev")
    before = case.invariants()
    snapshot = case.repo.tip()
    journal = story_event_path(case.story)
    raw = _provisional_git_blob(case.root, snapshot.revision, journal)
    plan_raw = _provisional_git_blob(case.root, plan.revision, journal)
    (changed,) = [
        row for row in _added(plan_raw, raw) if row["type"] == "core.state.changed"
    ]
    assert (
        changed["operation_id"],
        changed["data"]["from"]["state_id"],
        changed["data"]["to"]["state_id"],
    ) == (promoted["operation_id"], "plan", "dev")
    directive_path = directives._directive_path("dev")
    markdown = _provisional_git_blob(case.root, case.code_revision, directive_path)
    assert (
        git(case.root, "rev-parse", f"{case.code_revision}^{{tree}}") == case.code_tree
    )
    assert markdown == directives.DIRECTIVES["dev"].encode()
    assert (case.reader / directive_path).read_bytes() == directives.SUBSTITUTE

    payload, status = directives.cli(
        case.reader, "explain", case.story, *case.read_flags
    )
    result = ReadResult.model_validate_json(dumps(payload))
    assert (status, result.local, result.read.commit, result.read.tree) == (
        0,
        LocalOutcome.COMPLETED,
        snapshot.revision,
        snapshot.tree,
    )
    (row,) = result.read.rows
    assert (row.story_id, row.state) == (case.story, "dev")
    transition = result.read.transition
    assert (
        transition.mode,
        transition.source,
        transition.target,
        transition.operation,
        transition.outcome,
        transition.reason,
    ) == ("advisory", "dev", "review", None, LocalOutcome.COMPLETED, None)
    (guard,) = transition.guards
    assert (guard.guard, guard.slot, guard.status, guard.code) == (
        "core.dev.review-candidate-current",
        "onEnter",
        "unknown",
        "candidate-attempt-unavailable",
    )
    assert guard.reason == "The planning authority or implementation holder changed."
    assert transition.next_command == (
        "aitm",
        "promote",
        str(case.story),
        "--target",
        "review",
        "--binding",
        "<binding>",
        "--generation",
        "<generation>",
        "--session",
        "<session>",
    )
    assert transition.required_inputs == ("binding", "generation", "session")
    (directive,) = transition.directives
    assert (directive.capability_id, directive.status, directive.reason) == (
        "directive-dev.prepare",
        DirectiveStatus.AVAILABLE,
        None,
    )
    assert directive.content == DirectiveContent(
        path=directive_path,
        revision=case.code_revision,
        tree=case.code_tree,
        digest=sha256(markdown).hexdigest(),
        markdown=markdown.decode(),
    )
    assert case.invariants() == before
    assert _provisional_git_blob(case.root, case.repo.tip().revision, journal) == raw
    assert not case.trap.exists()
    (scratch / "dev-explain-proof.json").write_text(dumps(payload, indent=2) + "\n")
    return checkpoint(
        "current Dev directive",
        case.repo,
        case.story,
        {"promote to Dev": promoted["operation_id"], "explain": result.operation_id},
        snapshot=snapshot,
        observations=transition.model_dump(mode="json"),
    )


def _qualify_rerun(scratch, monkeypatch, policy_inputs):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.delenv("PYTHONPATH", raising=False)
    walk = RecoveryWalk(scratch, False, policy_inputs)
    author = walk.pickup()
    work = walk.work(author)
    original, old_raw, artifacts = _original(walk, author, work, retain=False)
    original_snapshot = walk.published()[0]
    retained_paths = (
        original.receipt_path,
        original.receipt.retro,
        walk.plan,
        capsule_path(walk.story, "original-reviewer"),
    )
    retained = {path: walk.blob(original_snapshot, path) for path in retained_paths}
    assert all(retained.values())
    run_directory = state_directory(walk.repo) / "verification" / "runs"
    original_runs = set(run_directory.iterdir())
    original_close = checkpoint(
        "original-unverified-close",
        walk.repo,
        walk.story,
        {"signoff": original.closure.operation_id},
        snapshot=original_snapshot,
        observations={
            "disposition": original.receipt.disposition,
            "generation": original.receipt.generation,
            "close_event": original.closure.id,
            "close_receipt_digest": original.receipt_digest,
            "source": original.pin.work.model_dump(mode="json"),
            "clock_event": original.clock.id,
            "clock_mode": original.clock.data["to"],
        },
    )

    refs = walk.refs(author.branch)
    authority, holder, subject = _claim(walk, original, old_raw, author, work, False)
    pending, pending_raw, state = walk.published()
    assert walk.refs(author.branch) == refs
    explained = ReadResult.model_validate_json(
        dumps(walk.command("explain", walk.story, *walk.read_flags))
    )
    assert walk.published()[:2] == (pending, pending_raw)
    assert walk.refs(author.branch) == refs
    assert state.domains["lifecycle"].workflow_state.state_id == "review"
    assert explained.local == LocalOutcome.COMPLETED
    assert (explained.read.commit, explained.read.tree) == (
        pending.revision,
        pending.tree,
    )
    transition = explained.read.transition
    assert transition is not None
    assert (
        transition.source,
        transition.target,
        transition.operation,
        transition.outcome,
        transition.reason,
    ) == (
        "review",
        "done",
        "core.story.finalize-delivery",
        LocalOutcome.UNAVAILABLE,
        "dedicated transition operation is unavailable",
    )
    assert [
        (guard.guard, guard.slot, guard.status, guard.code, guard.reason)
        for guard in transition.guards
    ] == [
        (
            "core.closeout.complete",
            "onExit",
            "unknown",
            "local-delivery-evidence-unavailable",
            None,
        ),
        (
            "core.closeout.terminal-disposition-valid",
            "onEnter",
            "unknown",
            "local-delivery-evidence-unavailable",
            None,
        ),
    ]
    assert transition.pending_actions == ()
    assert transition.next_command == (
        "aitm",
        "signoff",
        str(walk.story),
        "--binding",
        "<binding>",
        "--generation",
        "<generation>",
        "--session",
        "<session>",
        "--retro",
        "<retrospective>",
        "--confidence",
        "<confidence>",
    )
    assert transition.required_inputs == (
        "binding",
        "generation",
        "session",
        "retrospective",
        "confidence",
    )
    claim = {row["id"]: row["operation_id"] for row in _added(old_raw, pending_raw)}
    holder_explain = checkpoint(
        "evidence-holder-and-explain",
        walk.repo,
        walk.story,
        {
            "reopen": claim[subject.reopen_event],
            "bind": claim[subject.holder_event],
            "explain": explained.operation_id,
        },
        snapshot=pending,
        observations=transition.model_dump(mode="json"),
    )

    review_id = _reconcile(walk, original, holder, work, False)
    activated, activated_raw, _ = walk.published()
    assert walk.refs(author.branch) == refs
    recovery_rows = _added(pending_raw, activated_raw)
    prepared, admitted, started, finished, verified, recorded, activation, stop = (
        recovery_rows
    )
    assert [row["type"] for row in recovery_rows] == [
        *["core.execution.recorded"] * 4,
        "core.verification.recovery-effective",
        "core.review.recorded",
        "core.review.activated",
        CLOCK,
    ]
    assert [
        row["data"]["phase"] for row in (prepared, admitted, started, finished)
    ] == ["prepared", "admitted", "started", "finished"]
    assert activation["data"]["review_id"] == recorded["data"]["review_id"] == review_id
    assert stop["data"]["cause_event_id"] == activation["id"]
    _refuse_scope(walk, author, holder, subject, work)
    assert walk.published()[:2] == (activated, activated_raw)
    managed_activation = checkpoint(
        "managed-verification-and-review-activation",
        walk.repo,
        walk.story,
        {
            "test-prepare": prepared["operation_id"],
            "test": verified["operation_id"],
            "review": recorded["operation_id"],
            "reconcile": activation["operation_id"],
        },
        snapshot=activated,
        observations={
            "generation": holder.generation,
            "verification_event": verified["id"],
            "review_recorded_event": recorded["id"],
            "review_activation_event": activation["id"],
            "reviewed_source": activation["data"]["source"],
            "clock_event": stop["id"],
            "clock_mode": stop["data"]["to"],
            "clock_cause_event": stop["data"]["cause_event_id"],
            "earlier_generation_fenced": author.generation,
        },
    )

    _deliver(walk, original, holder, review_id, work)
    delivered, delivered_raw, _ = walk.published()
    (delivery,) = _added(activated_raw, delivered_raw)
    assert delivery["type"] == "core.delivery.verified"
    delivery_observed = checkpoint(
        "verified-delivery",
        walk.repo,
        walk.story,
        {"deliver": delivery["operation_id"]},
        snapshot=delivered,
        observations={
            "delivery_event": delivery["id"],
            "generation": delivery["data"]["generation"],
            "source": delivery["data"]["source"],
            "target": delivery["data"]["target"],
            "result_ref": delivery["data"]["result_ref"],
            "receipt_digest": delivery["data"]["receipt_digest"],
        },
    )

    signoff_args = walk.signoff("recovery-delivered", holder)
    signed = CommandResult.model_validate_json(
        dumps(walk.command(*signoff_args, publication=walk.publication))
    )
    final, raw, state = walk.published()
    replay = CommandResult.model_validate_json(
        dumps(walk.command(*signoff_args, publication=walk.publication))
    )
    assert replay.operation_id == signed.operation_id
    assert walk.published()[:2] == (final, raw)
    assert walk.refs(author.branch) == (work.commit, work.commit)
    history = read_recovery_closeouts(
        walk.installation,
        snapshot=final,
        state=state,
        subject=subject,
        before_sequence=state.next_sequence,
    )
    assert isinstance(history, RecoveryCloseoutHistory), history
    assert raw.startswith(delivered_raw)
    journal_read, *frozen_reads = history.original.reads
    assert (journal_read.path, journal_read.digest) == (
        walk.journal,
        sha256(raw).hexdigest(),
    )
    assert tuple(frozen_reads) == original.reads[1:]
    assert replace(history.original, reads=original.reads) == original
    closed = history.delivered
    assert closed is not None
    assert closed.receipt.disposition == "delivered"
    assert (
        closed.closure.operation_id
        == signed.operation_id
        != authority.origin.close_operation
    )
    assert closed.receipt.generation == holder.generation
    assert closed.receipt.delivery_digest == closed.delivery.digest
    assert f"recovery-delivery:{delivery['id']}" in closed.receipt.proof_refs
    assert closed.delivery.result == work
    assert closed.delivery.review.activation_event == activation["id"]
    assert closed.delivery.review.recovery == closed.receipt.recovery_delivery
    assert (
        walk.blob(final, walk.close_path(signed.operation_id)) == closed.receipt.content
    )
    assert (
        sha256(walk.blob(final, closed.receipt.retro)).hexdigest()
        == closed.receipt.retro_digest
    )
    assert state.domains["lifecycle"].workflow_state.state_id == "done"
    assert {path: walk.blob(final, path) for path in retained_paths} == retained
    assert len(set(run_directory.iterdir()) - original_runs) == 1
    clocks = _clocks(raw)
    assert clocks[:-3] == _clocks(old_raw)
    recovery_clock_modes = [loads(row)["data"]["to"] for row in clocks[-3:]]
    assert recovery_clock_modes == [
        "active",
        "review-stopped",
        "terminal-closed",
    ]
    for path, content in artifacts.items():
        if path.name == "receipt.json":
            assert not path.exists()
        else:
            assert path.read_bytes() == content
    closed_and_replayed = checkpoint(
        "delivered-signoff-and-cold-replay",
        walk.repo,
        walk.story,
        {"signoff": signed.operation_id, "replay": replay.operation_id},
        snapshot=final,
        observations={
            "disposition": closed.receipt.disposition,
            "generation": closed.receipt.generation,
            "close_event": closed.closure.id,
            "retained_close_event": history.original.closure.id,
            "delivery_digest": closed.receipt.delivery_digest,
            "delivery_event": delivery["id"],
            "source": closed.delivery.result.model_dump(mode="json"),
            "clock_modes": recovery_clock_modes,
            "replay_outcome": replay.local.value,
            "replay_preserved_planning_and_code": True,
        },
    )
    return (
        original_close,
        holder_explain,
        managed_activation,
        delivery_observed,
        closed_and_replayed,
    )


@dataclass(frozen=True)
class RecoveryFixture:
    scenario: Literal["authored", "provisional", "rerun"]
    root: Path
    environment: pytest.MonkeyPatch
    policy_inputs: tuple


@dataclass(frozen=True)
class RecoveryCheckpoint:
    label: str
    repository: Path
    story: int
    code_commit: str
    code_tree: str
    planning_commit: str
    planning_tree: str
    journal_sha256: str
    operations: dict[str, str]
    observations: dict | None


@dataclass(frozen=True)
class QualificationReport:
    scenario: str
    checkpoints: tuple[RecoveryCheckpoint, ...]


def checkpoint(label, repo, story, operations, *, snapshot=None, observations=None):
    """Record coordinates from the actual disposable Git object store."""
    snapshot = repo.tip() if snapshot is None else snapshot
    journal = story_event_path(story)
    raw = repo.read_blobs(snapshot.tree, (journal,))[journal]
    assert raw is not None
    assert repo.commit_tree_oid(snapshot.revision) == snapshot.tree
    code = git(repo.root, "rev-parse", "HEAD")
    assert all(operations.values())
    return RecoveryCheckpoint(
        label,
        repo.root,
        story,
        code,
        repo.commit_tree_oid(code),
        snapshot.revision,
        snapshot.tree,
        sha256(raw).hexdigest(),
        operations,
        observations,
    )


def run_lifecycle_recovery(fixture_policy: RecoveryFixture) -> QualificationReport:
    """Qualify one recovery scenario using installed Core in disposable Git."""
    qualifier = {
        "authored": _qualify_authored,
        "provisional": _qualify_provisional,
        "rerun": _qualify_rerun,
    }[fixture_policy.scenario]
    checkpoints = qualifier(
        fixture_policy.root,
        fixture_policy.environment,
        fixture_policy.policy_inputs,
    )
    return QualificationReport(fixture_policy.scenario, checkpoints)


def _check_scenario(scenario, root, environment, policy_inputs):
    report = run_lifecycle_recovery(
        RecoveryFixture(scenario, root, environment, policy_inputs)
    )
    assert report.scenario == scenario and len(report.checkpoints) >= 3
    assert len({point.label for point in report.checkpoints}) == len(report.checkpoints)
    (root / "qualification-proof.json").write_text(
        dumps(asdict(report), default=str, indent=2) + "\n"
    )


def test_authored_sync_and_late_activation(tmp_path, monkeypatch, policy_inputs):
    _check_scenario("authored", tmp_path, monkeypatch, policy_inputs)


def test_provisional_attempt(tmp_path, monkeypatch, policy_inputs):
    _check_scenario("provisional", tmp_path, monkeypatch, policy_inputs)


def test_evidence_only_rerun(tmp_path, monkeypatch, policy_inputs):
    _check_scenario("rerun", tmp_path, monkeypatch, policy_inputs)
