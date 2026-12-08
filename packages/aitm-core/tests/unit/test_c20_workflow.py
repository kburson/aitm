"""Semantic identity decisions across two workers on seeded planning history."""

from dataclasses import replace
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath
from types import SimpleNamespace

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome, PublicationOutcome, RefObservation
from aitm_core.models.identity import DraftSource
from aitm_core.providers.backlog import GraduationIntent, IssueRef
from aitm_core.providers.identity import (
    DispatchClaim,
    IdentityAuthority,
    IdentityConflict,
    IssuedRecord,
    IssueOwner,
    ReservationRecord,
)
from aitm_core.services import CommandService
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.git_backend import GitBackend
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.c20 import Issuer, plan_entry
from tests.support.planning_repository import REMOTE, DiscardRepository
from tests.unit.test_c19_workflow import draft


def record_path(reservation, filename):
    return f".aitm/identity/{reservation.key}/{filename}"


def owner_path(issue):
    key = sha256(
        dumps(issue.model_dump(mode="json"), sort_keys=True).encode()
    ).hexdigest()
    return f".aitm/identity/{key}/owner.json"


def wire(record):
    return record.model_dump_json().encode()


def require_write(boundary, path, expected_writes, *pins):
    matches = [
        entry
        for entry in boundary.transactions
        if any(w.path == path for w in entry[2].change.writes)
    ]
    [(repo, before, operation, result)] = matches
    writes = {w.path: w.content for w in operation.change.writes}
    assert writes == expected_writes
    read_paths = set(writes) | set(pins)
    blobs = repo.read_blobs(before.tree, tuple(read_paths))
    assert all(blobs[path] is None for path in writes)
    assert {r.path: r.digest for r in operation.change.read_set} == {
        path: sha256(raw).hexdigest() if raw is not None else None
        for path, raw in blobs.items()
    }
    assert result.command.local == LocalOutcome.COMPLETED
    assert (
        boundary.commands[operation.operation_id].publication
        == PublicationOutcome.VERIFIED
    )
    assert repo.parent(result.snapshot) == before.revision
    assert repo.read_blobs(result.snapshot.tree, tuple(writes)) == writes
    assert (result.snapshot.revision, before.revision) in repo.lease_attempts
    assert result.snapshot.revision in repo._lineage(repo.shared.revision)


@pytest.fixture
def boundary(tmp_path, monkeypatch):
    entity, document = draft("frozen", "frozen-draft")
    left = DiscardRepository(tmp_path / "left", {entity.document: document})
    right = left.join_worker(tmp_path / "right")
    observations = []
    transactions = []
    commands = {}
    original_transact = GitBackend.transact
    original_execute = CommandService.execute

    def transaction(backend, operation, before):
        result = original_transact(backend, operation, before)
        transactions.append((backend.repository, before, operation, result))
        return result

    def execute(service, operation, before, prepared):
        outcome = original_execute(service, operation, before, prepared)
        commands[operation.operation_id] = outcome.command
        return outcome

    def refresh(request):
        repo = request.installation.repository
        prior, current = repo.observe_shared()
        observations.append((repo, prior.revision, current.revision))
        remote = RefObservation(
            ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
        )
        return RefreshedViews(
            local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
            planning=RefObservation(ref=PLANNING, observed_commit=current.revision),
            shared=SharedFrontier(
                ContinuityStatus.VERIFIED,
                repo.genesis.revision,
                repo.shared.revision,
                remote,
                False,
            ),
            code_freshness=Freshness.FRESH,
        )

    def anchor(repo):
        configured = installation(repo, repo.genesis.revision)
        return replace(
            configured,
            store=configured.store.model_copy(update={"planning_remote": REMOTE}),
        )

    monkeypatch.setattr(fetch, "refresh_refs", refresh)
    monkeypatch.setattr(GitBackend, "transact", transaction)
    monkeypatch.setattr(CommandService, "execute", execute)
    provider = Issuer(anchor(left).issuer)

    return SimpleNamespace(
        left=left,
        right=right,
        sender=IdentityAuthority(anchor(left), provider),
        observer=IdentityAuthority(anchor(right), provider),
        cold=lambda: IdentityAuthority(
            anchor(left.join_worker(tmp_path / "cold")), provider
        ),
        provider=provider,
        transactions=transactions,
        commands=commands,
        observations=observations,
        entity=entity,
        document=document,
    )


def test_shared_semantic_reservation_joins_and_rejects_drift(boundary):
    repo = boundary.left
    start = repo.shared
    intent = plan_entry("original", boundary.provider.issuer)
    reservation = boundary.sender.reserve_identity(intent)
    after = repo.shared
    path = record_path(reservation, "reservation.json")
    expected = wire(ReservationRecord(reservation=reservation))
    assert path == f".aitm/identity/{intent.source.semantic_key}/reservation.json"
    assert (
        boundary.observer.reserve_identity(
            plan_entry("different-request", boundary.provider.issuer)
        )
        == reservation
    )
    assert reservation.intent.operation_id == "original"
    with pytest.raises(IdentityConflict, match="frozen"):
        boundary.observer.reserve_identity(
            plan_entry("changed", boundary.provider.issuer, entry_digest="d" * 64)
        )
    assert repo.shared == after and repo.parent(after) == start.revision
    assert repo.read_blobs(after.tree, (path,))[path] == expected
    assert (boundary.right, start.revision, after.revision) in boundary.observations
    assert boundary.right.tip() == after and boundary.left.code == boundary.right.code
    assert len(repo.lease_attempts) == 1 and not boundary.right.lease_attempts
    require_write(
        boundary, path, {path: expected}, record_path(reservation, "graduated.json")
    )


def test_lost_reply_is_adopted_once_by_another_worker(boundary):
    repo, provider = boundary.left, boundary.provider
    reservation = boundary.sender.reserve_identity(
        plan_entry("original", provider.issuer)
    )
    joined = boundary.observer.reserve_identity(
        plan_entry("other-request", provider.issuer)
    )
    claim_path = record_path(reservation, "claim-1.json")
    issue_path = record_path(reservation, "issue.json")
    issue = IssueRef(issuer=provider.issuer, number=42)
    order = []

    def observe_while_sending():
        (claim,) = provider.sent
        assert repo.trees[repo.shared.tree][claim_path] == wire(claim)
        assert not provider.observed
        order.append("send saw durable claim")
        observed = boundary.observer.dispatch_or_observe(joined)
        assert observed.issue == issue
        assert provider.observed == [claim]
        order.append("other worker durably observed issue")

    provider.lose_reply = True
    provider.compete = observe_while_sending
    first = boundary.sender.dispatch_or_observe(reservation)
    assert first.status in {"uncertain", "issued"}
    provider.lose_reply = False
    provider.compete = None
    assert order == ["send saw durable claim", "other worker durably observed issue"]
    issued = boundary.sender.dispatch_or_observe(reservation)
    assert issued.issue == issue
    assert boundary.observer.dispatch_or_observe(joined) == issued
    assert boundary.cold().dispatch_or_observe(reservation) == issued
    (claim,) = provider.sent
    assert claim.generation == 1 and provider.observed == [claim]
    ref_key = sha256(
        f"{boundary.sender.installation.store.store_uuid}\0{reservation.key}\0{claim.token}".encode()
    ).hexdigest()
    ref = f"refs/aitm/issuer-observations/{ref_key}"
    assert ref not in repo.outbound
    observer = boundary.right
    raw = wire(IssuedRecord(claim=claim.token, result=issued))
    assert observer.objects[observer.outbound[ref]] == raw
    assert observer.outbound[ref] not in repo.objects
    files = repo.trees[repo.shared.tree]
    assert {
        p for p in files if p.startswith(f".aitm/identity/{reservation.key}/claim-")
    } == {claim_path}
    require_write(
        boundary,
        claim_path,
        {claim_path: wire(claim)},
        record_path(reservation, "reservation.json"),
        issue_path,
    )
    owner = owner_path(issue)
    require_write(
        boundary,
        issue_path,
        {issue_path: raw, owner: wire(IssueOwner(issue=issue, key=reservation.key))},
        record_path(reservation, "reservation.json"),
        claim_path,
        record_path(reservation, "claim-2.json"),
    )


def test_only_fenced_absence_authorizes_next_dispatch_generation(boundary):
    provider = boundary.provider
    reservation = boundary.sender.reserve_identity(
        plan_entry("original", provider.issuer)
    )
    provider.unsupported = True
    assert boundary.sender.dispatch_or_observe(reservation).status == "uncertain"
    (first,) = provider.sent
    original = boundary.left.shared
    assert boundary.observer.cancel(reservation).status == "uncertain"
    provider.unsupported = False
    assert boundary.observer.dispatch_or_observe(reservation).status == "uncertain"
    assert boundary.left.shared == original and provider.sent == [first]
    provider.fenced = True
    assert boundary.observer.cancel(reservation).status == "uncertain"
    assert boundary.left.shared == original and provider.sent == [first]
    result = boundary.observer.dispatch_or_observe(reservation)
    issue = IssueRef(issuer=provider.issuer, number=43)
    assert result.issue == issue and result.status == "issued"
    first, second = provider.sent
    assert first.generation == 1 and second.generation == 2
    assert second.prior is not None and second.prior.claim == first.token
    assert second.prior.fence_proof == "prior-sender-terminated"
    assert second.prior.result.status == "absent-with-proof"
    assert second.prior.result.absence_proof == "provider-definitive-absence"
    assert second.token != first.token
    assert boundary.cold().dispatch_or_observe(reservation) == result
    assert provider.sent == [first, second]
    assert provider.observed == [first] * 4
    files = boundary.left.trees[boundary.left.shared.tree]
    c1, c2 = (record_path(reservation, f"claim-{n}.json") for n in (1, 2))
    issue_path = record_path(reservation, "issue.json")
    reservation_path = record_path(reservation, "reservation.json")
    assert DispatchClaim.model_validate_json(files[c1]) == first
    assert DispatchClaim.model_validate_json(files[c2]) == second
    raw = wire(IssuedRecord(claim=second.token, result=result))
    require_write(boundary, c2, {c2: wire(second)}, reservation_path, issue_path, c1)
    owner = owner_path(issue)
    require_write(
        boundary,
        issue_path,
        {issue_path: raw, owner: wire(IssueOwner(issue=issue, key=reservation.key))},
        reservation_path,
        c2,
        record_path(reservation, "claim-3.json"),
    )


def test_unprepared_source_and_foreign_issuer_cannot_reserve(boundary):
    provider = boundary.provider
    start = boundary.left.shared
    intent = plan_entry("original", provider.issuer)
    with pytest.raises(IdentityConflict, match="prepared"):
        boundary.sender.reserve_identity(
            GraduationIntent(
                operation_id="legacy",
                source_kind="draft",
                source_id="legacy",
                source_digest="a" * 64,
                issuer=provider.issuer,
                shared=True,
            )
        )
    anchor = boundary.sender.installation
    foreign = replace(
        anchor,
        issuer=anchor.issuer.model_copy(update={"backlog_repository": "foreign"}),
    )
    with pytest.raises(IdentityConflict, match="issuer"):
        IdentityAuthority(foreign, provider).reserve_identity(intent)
    assert boundary.left.shared == start and not boundary.transactions
    assert not provider.sent and not provider.observed


@pytest.mark.parametrize("edit", ["document", "attachment"])
def test_changed_frozen_draft_cannot_dispatch(boundary, edit):
    repo = boundary.left
    snapshot = repo.shared
    entity, raw = boundary.entity, boundary.document
    folder = str(PurePosixPath(entity.document).parent)
    old_folder = repo._git("rev-parse", f"{snapshot.tree}:{folder}").decode().strip()
    source = DraftSource(
        entity=entity,
        snapshot=SourceSnapshot(commit=snapshot.revision, tree=snapshot.tree),
        draft_tree=old_folder,
        document_digest=sha256(raw).hexdigest(),
    )
    intent = GraduationIntent(
        operation_id="draft-intent",
        issuer=boundary.provider.issuer,
        shared=True,
        source=source,
        delivery_target=plan_entry("unused", boundary.provider.issuer).delivery_target,
    )
    reservation = boundary.sender.reserve_identity(intent)
    before = repo.shared
    changed = (
        {entity.document: raw + b"Edited after reservation\n"}
        if edit == "document"
        else {f"{folder}/attachments/new.txt": b"New attachment"}
    )
    repo.shared = repo.create_commit(before, changed, "fixture-external-change")
    with pytest.raises(IdentityConflict, match="frozen source"):
        boundary.observer.dispatch_or_observe(reservation)
    assert (
        boundary.right.tip() == repo.shared
        and repo.parent(repo.shared) == before.revision
    )
    assert repo.read_tree(source.snapshot.commit) == snapshot
    assert repo.trees[snapshot.tree][entity.document] == raw
    files = repo.trees[repo.shared.tree]
    assert files[entity.document] == (
        raw if edit == "attachment" else changed[entity.document]
    )
    assert (
        repo._git("rev-parse", f"{repo.shared.tree}:{folder}").decode().strip()
        != old_folder
    )
    assert files[record_path(reservation, "reservation.json")] == wire(
        ReservationRecord(reservation=reservation)
    )
    assert record_path(reservation, "claim-1.json") not in files
    assert not boundary.provider.sent and not boundary.provider.observed


def test_existing_issue_owner_fences_another_semantic_reservation(boundary):
    sender, observer, provider = boundary.sender, boundary.observer, boundary.provider
    provider.issue = IssueRef(issuer=provider.issuer, number=43)
    incumbent = sender.reserve_identity(plan_entry("incumbent", provider.issuer))
    result = sender.dispatch_or_observe(incumbent)
    assert result.issue == provider.issue
    repo = boundary.left
    path = owner_path(provider.issue)
    prior_owner = repo.trees[repo.shared.tree][path]
    contender = observer.reserve_identity(
        plan_entry("other", provider.issuer, key="unrelated")
    )
    for _ in range(2):
        with pytest.raises(IdentityConflict, match="another semantic reservation"):
            observer.dispatch_or_observe(contender)
    assert repo.trees[repo.shared.tree][path] == prior_owner
    assert IssueOwner.model_validate_json(prior_owner).key == incumbent.key
    assert record_path(contender, "issue.json") not in repo.trees[repo.shared.tree]
    assert boundary.cold().dispatch_or_observe(incumbent) == result
    assert [claim.key for claim in provider.sent] == [incumbent.key, contender.key]
    for worker in (repo, boundary.right):
        assert worker._git("for-each-ref", "--format=%(refname)", "refs/heads") == (
            b"refs/heads/records\nrefs/heads/trunk\n"
        )
        assert all(
            r.startswith(
                (
                    "refs/aitm/issuer-observations/",
                    "refs/aitm/publication/",
                    "refs/aitm/recovery/",
                )
            )
            for r in worker.outbound
        )
