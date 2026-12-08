"""Deterministic custody proof and operation boundaries."""

from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from json import dumps, loads
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from aitm_core import graduation
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptClosed, ClockChanged
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import BacklogIssuer
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import ExpansionCustody, ExpansionReserved
from aitm_core.models.identity import DeliveryTarget, DraftSource, FrozenFinalization
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers import identity
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
    IssueRef,
)
from aitm_core.providers.identity import (
    DispatchClaim,
    DispatchObservation,
    IdentityAuthority,
    IdentityConflict,
    ReservationRecord,
    _qualified_stopped_absence,
    reservation_root,
)
from aitm_core.relationships import EventContext, read_graph
from aitm_core.rules import expansion
from aitm_core.rules.expansion import _CUSTODY_OPERATION
from aitm_core.rules.trips import stopped_custody_inputs
from aitm_core.services import ServicePorts, expansion_graduation
from aitm_core.store.backend import (
    OperationContext,
    OperationResult,
    Snapshot,
    evaluate_operation,
)
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.objects import Repository
from tests.integration.test_c22 import OWNER, STAMP, with_attempt
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.c20 import Issuer, plan_entry
from tests.support.memory_refs import MemoryRefs
from tests.unit.test_c15 import graduated


def test_custody_proofs_are_disjoint():
    commit = "b" * 40
    common = dict(
        attempt="first",
        generation=1,
        reservation="held",
        semantic_key="a" * 64,
        verified_at=commit,
        disposition="no-child",
    )
    local = (f"local-allocation-fenced:{commit}",)
    protocol = (f"protocol-no-send:{commit}",)
    provider = (f"ordered-provider-observation:{commit}",)
    branches = {
        "local-allocation": (local, {}),
        "protocol-no-send": (protocol, {}),
        "provider-claim": (
            provider,
            dict(claim="claim", fence="provider-fence", absence="fresh-observation"),
        ),
    }
    for authority, (expected, fields) in branches.items():
        for proof in (local, protocol, provider):
            if proof == expected:
                assert (
                    ExpansionCustody(
                        **common, authority=authority, proof_refs=proof, **fields
                    ).authority
                    == authority
                )
            else:
                with pytest.raises(ValidationError, match="authority proof disagree"):
                    ExpansionCustody(
                        **common, authority=authority, proof_refs=proof, **fields
                    )
    with pytest.raises(ValidationError, match="authority proof disagree"):
        ExpansionCustody(
            **common, authority="local-allocation", proof_refs=local, issue=42
        )


def test_absence_requires_enforceable_fence_for_exact_inflight_claim():
    issuer = BacklogIssuer(
        backlog="external", backlog_repository="fixture", numbering_namespace="issues"
    )
    intent = plan_entry("operation", issuer)
    reservation = IdentityReservation(intent=intent, key=intent.source.semantic_key)
    pinned = DispatchClaim(
        key=reservation.key, generation=1, token="claim", origin_digest="c" * 64
    )
    legacy = DispatchClaim(key=reservation.key, generation=1, token="legacy")
    assert '"origin_digest"' not in legacy.model_dump_json()
    assert (
        DispatchClaim.model_validate_json(pinned.model_dump_json()).origin_digest
        == "c" * 64
    )
    observation = DispatchObservation(
        claim=pinned.token,
        result=IdentityResult(
            reservation=reservation, status="absent-with-proof", absence_proof="fresh"
        ),
        fence_proof="enforced-provider-fence",
    )
    in_flight = []

    def finish_after_observation():
        if not in_flight:
            pytest.fail("Fixture sent no request before the observation")
        if in_flight.pop() != pinned:
            return
        raise RuntimeError("Provider rejected the delayed request under its fence")

    in_flight.append(pinned)
    assert not _qualified_stopped_absence(
        SimpleNamespace(), reservation, pinned, observation
    )
    provider = SimpleNamespace(
        verify_sender_fence=lambda r, c, p: (
            (r, c, p) == (reservation, pinned, observation.fence_proof)
        )
    )
    assert _qualified_stopped_absence(provider, reservation, pinned, observation)
    assert not _qualified_stopped_absence(provider, reservation, legacy, observation)
    with pytest.raises(RuntimeError, match="Provider rejected"):
        finish_after_observation()


def test_custody_category_grants_no_default_authority():
    operation = Operation(
        operation_id="scope",
        owner=OperationOwner(actor=EventActor(kind="tool", harness="fixture")),
        policy_digest="a" * 64,
        category=OperationCategory.STOP_RECONCILIATION,
        change=RelatedWriteSet(read_set=()),
        intent=FinalizationIntent(
            kind=_CUSTODY_OPERATION[0],
            version=1,
            related_preconditions=(),
            payload=b"{}",
        ),
    )
    snapshot = Snapshot("fixture", "a" * 40, "b" * 40)
    unregistered = evaluate_operation(
        operation, snapshot, {}, ports=ServicePorts(), categories={}
    )
    assert unregistered.outcome == LocalOutcome.REFUSED
    assert unregistered.reason == "operation-category-out-of-scope"
    registered = evaluate_operation(
        operation,
        snapshot,
        {},
        ports=ServicePorts(),
        categories={_CUSTODY_OPERATION: OperationCategory.STOP_RECONCILIATION},
    )
    assert registered.outcome == LocalOutcome.UNAVAILABLE
    assert registered.reason == "write-authorizer-unavailable"


class CustodyStore:
    """Only the read and atomic write operations used by the custody workflow."""

    validate_ref_name = Repository.validate_ref_name
    common_directory = Repository.common_directory
    read_tree_entries = Repository.read_tree_entries
    scoped_tree_path_names = Repository.scoped_tree_path_names
    resolve_retained_ref = Repository.resolve_retained_ref
    read_blob_object = Repository.read_blob_object
    subtree_oid = Repository.subtree_oid

    oid_length = 40
    ref = PLANNING

    def __init__(self, files, folder):
        self.folder = folder
        self.folder_tree = "a" * 40
        self.paths = {}
        self.history = {}
        self.refs = MemoryRefs({})
        self.publish(files)
        self.before_claim = None
        self.after_claim = None
        self.objects = {}

    @property
    def snapshot(self):
        return self.history[self.refs.refs[PLANNING]]

    def publish(self, files):
        number = len(self.history) + 1
        point = Snapshot("custody", f"{number:040x}", f"{number + 100:040x}")
        assert self.refs.compare_and_swap(
            PLANNING, point.revision, self.refs.refs.get(PLANNING, "0" * 40)
        )
        self.history[point.revision] = point
        self.paths[point.tree] = files
        return point

    def _oid(self, revision):
        assert revision in self.history or revision in self.objects
        return revision

    def read_tree(self, revision):
        return self.history[revision]

    def read_blobs(self, tree, paths):
        return {path: self.paths[tree].get(path) for path in paths}

    def write_blob(self, data):
        digest = sha256(data).hexdigest()[:40]
        self.objects[digest] = data
        return digest

    def _git(self, command, *args, data=None):
        if command == "check-ref-format":
            assert args == (DEFAULT,)
            return b""
        if command == "cat-file":
            assert args[0] == "blob"
            return self.objects[args[1]]
        assert command == "ls-tree"
        if args[:3] == ("-r", "-z", "--full-tree"):
            return b"".join(
                f"100644 blob {sha256(raw).hexdigest()[:40]}\t{path}\0".encode()
                for path, raw in self.paths[args[3]].items()
            )
        assert args[:3] == ("-r", "--name-only", "-z")
        return b"".join(
            path.encode() + b"\0"
            for path in self.paths[args[3]]
            if path.startswith(args[4] + "/")
        )

    def _run(self, command, *args):
        status, stdout = 0, b""
        if command == "merge-base":
            assert args[0] == "--is-ancestor" and all(
                x in self.history for x in args[1:]
            )
        elif command == "rev-parse" and args[0:2] == ("--verify", "--quiet"):
            ref = self.refs.refs.get(args[2])
            status, stdout = (0, ref.encode() + b"\n") if ref else (1, b"")
        elif command == "rev-parse":
            assert args[0] == "--verify"
            tree, folder = args[1].split(":", 1)
            assert tree in self.paths and folder == self.folder
            stdout = self.folder_tree.encode() + b"\n"
        else:
            assert command == "update-ref" and args[0] == "--no-deref"
            status = 0 if self.refs.compare_and_swap(*args[1:]) else 128
        return SimpleNamespace(returncode=status, stdout=stdout, stderr=b"")

    def mutate(self, installation, operation, expected, *, ports, categories=None):
        assert installation.repository is self and expected == self.snapshot
        claim = any(
            write.path.endswith("/claim-1.json") for write in operation.change.writes
        )
        if claim and self.before_claim:
            check = ports.attempt_preflight
            assert (
                check(OperationContext(operation, expected, ())).outcome.value
                == "passed"
            )
            self.before_claim()
            # The actual registered claim preflight must also reject a replay
            # against the winning Stop, independently of the old read-set check.
            with pytest.raises(
                IdentityConflict, match="fenced from new issuer authority"
            ):
                check(OperationContext(operation, self.snapshot, ()))
        current = self.snapshot
        paths = self.paths[current.tree]
        required = tuple(read.path for read in operation.change.read_set)
        choice = evaluate_operation(
            operation,
            current,
            self.read_blobs(current.tree, required),
            ports=ports,
            categories=categories or {},
        )
        if choice.outcome != LocalOutcome.COMPLETED:
            return self.result(operation, choice.outcome, PublicationOutcome.PENDING)
        updated = dict(paths)
        for path, raw in choice.writes.items():
            if raw is None:
                del updated[path]
            else:
                updated[path] = raw
        self.publish(updated)
        if claim and self.after_claim:
            self.after_claim()
        return self.result(
            operation, LocalOutcome.COMPLETED, PublicationOutcome.VERIFIED
        )

    def result(self, operation, local, publication):
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=local,
                publication=publication,
            ),
            self.snapshot,
        )


def extend_origin(raw, context, rows):
    current = fold(raw.splitlines(keepends=True), core_reducers())
    appended = expansion._append(context, current, raw, rows)
    return raw + b"".join(line + b"\n" for line in appended.records)


@pytest.fixture
def custody_boundary(monkeypatch):
    def make(origin=16):
        folder = ".aitm/drafts/2026-11/fixture"
        entity = EntityRef(identity="fixture-draft", document=f"{folder}/draft.md")
        document = b'---\n{"schema":"aitm.intake/v1","identity":"fixture-draft"}\n---\nDraft body\n'
        seed = loads(graduated())
        seed["story"] = origin
        log = with_attempt(dumps(seed).encode() + b"\n", origin)
        path = story_event_path(origin)
        other_path = story_event_path(16)
        files = {path: log, entity.document: document}
        if origin != 16:
            files[other_path] = graduated()
        repo = CustodyStore(files, folder)
        first = repo.snapshot
        anchor = installation(repo, first.revision)
        anchor = replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": "fixture"})
        )
        owner = OperationOwner(
            actor=OWNER.actor, binding="fixture-binding", generation=1
        )
        service = replace(expansion_graduation(anchor, owner), stamp=STAMP)
        spec = expansion.ExpansionAuthority(
            origin=origin,
            attempt="fixture-attempt",
            generation=1,
            reservation="held",
            kind="defect",
            draft_handle=entity.identity,
            reason="Fixture request",
            issuer_route="external",
        )
        finalizer = FinalizationIntent(
            kind=expansion.EXPANSION_FINALIZER,
            version=1,
            related_preconditions=(),
            payload=spec.model_dump_json().encode(),
        )
        intent = GraduationIntent(
            operation_id=spec.reservation,
            shared=True,
            issuer=anchor.issuer,
            kind=spec.kind,
            source=DraftSource(
                entity=entity,
                snapshot={"commit": first.revision, "tree": first.tree},
                draft_tree=repo.folder_tree,
                document_digest=sha256(document).hexdigest(),
            ),
            delivery_target=DeliveryTarget(
                repository=anchor.code_repository, ref=DEFAULT
            ),
            finalization=FrozenFinalization.from_intent(finalizer),
        )
        context = EventContext("reservation", owner, STAMP, "a" * 64)
        held = ExpansionReserved(
            attempt=spec.attempt,
            generation=1,
            reservation=spec.reservation,
            intent=intent.model_dump_json(),
            holder="fixture-binding",
        )
        paused = ClockChanged(
            attempt=spec.attempt,
            generation=1,
            cause_event_id=f"reservation:held:{origin}",
            **{"from": "active", "to": "expansion-paused"},
            observed_at=datetime.fromisoformat(STAMP),
            used_millis=0,
        )
        reservation = IdentityReservation(intent=intent, key=intent.source.semantic_key)
        root = reservation_root(reservation.key)
        active = extend_origin(
            log,
            context,
            (
                ("core.expansion.reserved", held, "held"),
                ("core.attempt.clock.changed", paused, "clock"),
            ),
        )
        repo.publish(
            {
                **files,
                path: active,
                f"{root}/reservation.json": ReservationRecord(reservation=reservation)
                .model_dump_json()
                .encode(),
            }
        )

        def preflight(installation, **kwargs):
            assert installation == anchor
            views = SimpleNamespace(
                code_freshness="fresh",
                planning=SimpleNamespace(observed_commit=repo.snapshot.revision),
                shared=SimpleNamespace(
                    status=ContinuityStatus.VERIFIED, valid_tip=repo.snapshot.revision
                ),
            )
            policy = SimpleNamespace(source=SimpleNamespace(digest="a" * 64))
            return SimpleNamespace(
                outcome=LocalOutcome.COMPLETED, policy=policy, views=views
            )

        def stop():
            current = repo.paths[repo.snapshot.tree]
            event = EventContext("stop", owner, STAMP, "a" * 64)
            closure = AttemptClosed(
                attempt=spec.attempt,
                generation=1,
                from_clock="expansion-paused",
                disposition="trip",
                reason="Fixture published Stop",
            )
            clock = ClockChanged(
                attempt=spec.attempt,
                generation=1,
                cause_event_id=f"stop:closed:{origin}",
                **{"from": "expansion-paused", "to": "terminal-closed"},
                observed_at=datetime.fromisoformat(STAMP),
                used_millis=0,
            )
            repo.publish(
                {
                    **current,
                    path: extend_origin(
                        current[path],
                        event,
                        (
                            ("core.attempt.closed", closure, "closed"),
                            ("core.attempt.clock.changed", clock, "clock"),
                        ),
                    ),
                }
            )

        monkeypatch.setattr(identity, "preflight_policy", preflight)
        monkeypatch.setattr(graduation, "preflight_policy", preflight)
        monkeypatch.setattr(identity, "mutate", repo.mutate)
        monkeypatch.setattr(expansion, "mutate", repo.mutate)
        provider = Issuer(anchor.issuer)
        authority = IdentityAuthority(anchor, provider)
        return SimpleNamespace(
            repo=repo,
            service=service,
            provider=provider,
            authority=authority,
            intent=intent,
            origin=origin,
            stop=stop,
            active=active,
            root=root,
            document=document,
            reservation=reservation,
            finalizer=finalizer,
        )

    return make


def custody_rows(boundary):
    graph = read_graph(boundary.repo, boundary.repo.snapshot)
    state = graph.states[boundary.origin]
    facts = state.domains["evidence"].facts.get("core.expansion.custody-recorded", ())
    return tuple(row.payload for row in facts)


def reconcile(boundary, *, service=None, authority=None):
    return expansion.reconcile_stopped_expansion(
        service or boundary.service,
        boundary.origin,
        boundary.intent.operation_id,
        external=authority or boundary.authority,
    )


@pytest.mark.parametrize("when", ["before", "after"])
def test_stop_fences_claim_or_send_at_its_exact_origin(custody_boundary, when):
    boundary = custody_boundary()
    setattr(boundary.repo, f"{when}_claim", boundary.stop)
    pending = boundary.service.finalize_external_identity(
        boundary.authority, boundary.reservation, boundary.finalizer
    )
    assert pending.command.local == LocalOutcome.UNAVAILABLE
    assert pending.command.publication == PublicationOutcome.PENDING
    assert boundary.provider.issue is None and boundary.provider.sent == []

    repo = boundary.repo
    path = f"{boundary.root}/claim-1.json"
    raw = repo.read_blobs(repo.snapshot.tree, (path,))[path]
    if when == "before":
        assert raw is None
        result = reconcile(boundary)
        assert result.command.local == LocalOutcome.UNAVAILABLE
        assert result.command.publication == PublicationOutcome.PENDING
        assert custody_rows(boundary) == ()
    else:
        claim = DispatchClaim.model_validate_json(raw)
        assert (claim.generation, claim.origin_digest) == (
            1,
            sha256(boundary.active).hexdigest(),
        )


def test_lost_reply_reconciles_exact_issue_once_after_restart(custody_boundary):
    boundary = custody_boundary()
    boundary.provider.lose_reply = True
    pending = boundary.service.finalize_external_identity(
        boundary.authority, boundary.reservation, boundary.finalizer
    )
    assert pending.command.local == LocalOutcome.UNAVAILABLE
    assert pending.command.publication == PublicationOutcome.PENDING
    (claim,) = boundary.provider.sent
    path = f"{boundary.root}/claim-1.json"
    repo = boundary.repo
    assert (
        DispatchClaim.model_validate_json(
            repo.read_blobs(repo.snapshot.tree, (path,))[path]
        )
        == claim
    )
    boundary.stop()
    restarted = IdentityAuthority(boundary.service.installation, boundary.provider)
    wrong = replace(
        boundary.service,
        owner=boundary.service.owner.model_copy(update={"generation": 2}),
    )
    with pytest.raises(IdentityConflict, match="authorized reservation holder"):
        reconcile(boundary, service=wrong, authority=restarted)
    issued = reconcile(boundary, authority=restarted)
    assert issued.command.local == LocalOutcome.COMPLETED
    assert issued.command.publication == PublicationOutcome.VERIFIED
    (custody,) = custody_rows(boundary)
    assert (custody.issue, custody.claim, custody.reservation) == (
        42,
        claim.token,
        boundary.intent.operation_id,
    )
    tip = repo.snapshot
    assert (
        reconcile(boundary, authority=restarted).command.publication
        == PublicationOutcome.VERIFIED
    )
    assert repo.snapshot == tip and boundary.provider.sent == [claim]
    graph = read_graph(repo, tip)
    assert (
        set(graph.stories) == {16} and graph.stories[16].relationships.blocked_by == ()
    )
    assert (
        graph.states[16].domains["attempts"].attempts["fixture-attempt"].clock_mode
        == "terminal-closed"
    )
    document = boundary.intent.source.entity.document
    assert repo.read_blobs(tip.tree, (document,))[document] == boundary.document


def test_custody_requires_ordered_fence_and_retains_contradictory_observation(
    custody_boundary, monkeypatch
):
    boundary = custody_boundary(17)
    uncertain = boundary.service.finalize_external_identity(
        boundary.authority, boundary.reservation, boundary.finalizer
    )
    assert uncertain.command.publication == PublicationOutcome.PENDING
    (claim,) = boundary.provider.sent
    boundary.stop()
    assert reconcile(boundary).command.local == LocalOutcome.UNAVAILABLE
    assert custody_rows(boundary) == ()
    boundary.provider.fenced = True
    boundary.provider.verify_sender_fence = lambda reservation, current, proof: (
        reservation == boundary.reservation
        and current == claim
        and proof == "prior-sender-terminated"
    )
    assert reconcile(boundary).command.publication == PublicationOutcome.VERIFIED
    rows = custody_rows(boundary)
    assert [row.disposition for row in rows] == ["sender-fenced", "no-child"]
    repo = boundary.repo
    list_scope = Mock(wraps=repo.scoped_tree_path_names)
    monkeypatch.setattr(repo, "scoped_tree_path_names", list_scope)
    state = read_graph(repo, repo.snapshot).states[17]
    attempt = state.domains["attempts"].attempts["fixture-attempt"]
    pinned, issued = stopped_custody_inputs(repo, repo.snapshot, state, attempt)
    list_scope.assert_called_once_with(repo.snapshot.tree, boundary.root)
    assert not issued
    assert (
        DispatchClaim.model_validate_json(pinned[f"{boundary.root}/claim-1.json"])
        == claim
    )
    assert pinned[f"{boundary.root}/claim-2.json"] is None
    boundary.provider.issue = IssueRef(issuer=boundary.provider.issuer, number=43)
    with pytest.raises(IdentityConflict, match="contradicts retained terminal custody"):
        reconcile(boundary)
    graph = read_graph(boundary.repo, boundary.repo.snapshot)
    assert set(graph.stories) == {16, 17}
    assert (
        graph.states[17].domains["attempts"].attempts["fixture-attempt"].clock_mode
        == "terminal-closed"
    )
    assert custody_rows(boundary) == rows and boundary.provider.sent == [claim]
    assert (
        boundary.authority.observe_stopped(boundary.intent).issue
        == boundary.provider.issue
    )
