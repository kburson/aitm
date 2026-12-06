"""Exercise reservation, durable issuance, and dispatch refusals with fake ports."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import BacklogIssuer, DeliveryTarget
from aitm_core.models.identity import PlanEntrySource, SourceDescription
from aitm_core.models.operations import ReadExpectation
from aitm_core.providers import identity
from aitm_core.providers.backlog import (
    GraduationIntent,
    IdentityReservation,
    IdentityResult,
    IssueRef,
)
from aitm_core.rules import expansion
from aitm_core.store.backend import Snapshot

POLICY = "a" * 64
SNAPSHOT = Snapshot("planning", "b" * 40, "c" * 40)
ISSUER = BacklogIssuer(
    backlog="local", backlog_repository="repo/project", numbering_namespace="local"
)
ISSUE = IssueRef(issuer=ISSUER, number=32)
SOURCE = PlanEntrySource(
    parent=31,
    entry_key="worker",
    design_digest=POLICY,
    plan_digest=POLICY,
    entry_digest=POLICY,
    descriptor=SourceDescription(title="Worker", scope="Worker scope"),
)
INTENT = GraduationIntent(
    operation_id="graduate-1",
    issuer=ISSUER,
    shared=False,
    source=SOURCE,
    delivery_target=DeliveryTarget(repository="repo/project", ref="refs/heads/trunk"),
)
RESERVATION = IdentityReservation(intent=INTENT, key=SOURCE.semantic_key)
ROOT = identity.reservation_root(RESERVATION.key)
CLAIM = identity.DispatchClaim(key=RESERVATION.key, generation=1, token="sender")
ISSUED = IdentityResult(
    reservation=RESERVATION,
    status="issued",
    issue=ISSUE,
    evidence=("provider-observed",),
)
RECORD = identity.IssuedRecord(claim=CLAIM.token, result=ISSUED)
OWNER = identity.IssueOwner(issue=ISSUE, key=RESERVATION.key)
VIEW = identity._View(SNAPSHOT, POLICY)


def absence():
    result = IdentityResult(
        reservation=RESERVATION, status="absent-with-proof", absence_proof="absent"
    )
    return identity.DispatchObservation(
        claim=CLAIM.token, result=result, fence_proof="stopped"
    )


@pytest.fixture
def authority(monkeypatch):
    repo = Mock(oid_length=40)
    repo.read_tree.return_value = SNAPSHOT
    repo.resolve_retained_ref.return_value = None
    repo._run.return_value = SimpleNamespace(returncode=0, stderr=b"")
    provider = Mock(issuer=INTENT.issuer)
    installation = SimpleNamespace(
        repository=repo,
        issuer=INTENT.issuer,
        store=SimpleNamespace(store_uuid="local", planning_remote=None),
    )
    preflight = Mock(
        return_value=SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=SimpleNamespace(source=SimpleNamespace(digest=POLICY)),
            views=SimpleNamespace(
                code_freshness=identity.Freshness.FRESH,
                planning=SimpleNamespace(observed_commit=SNAPSHOT.revision),
                shared=None,
            ),
        )
    )
    monkeypatch.setattr(identity, "preflight_policy", preflight)
    return SimpleNamespace(
        repo=repo,
        provider=provider,
        installation=installation,
        preflight=preflight,
        client=identity.IdentityAuthority(installation, provider),
        blobs={},
    )


@pytest.mark.parametrize(
    "mode",
    [
        "shared-mismatch",
        "failed-policy",
        "shared-absent",
        "no-tip",
        "local-valid",
        "shared-valid",
    ],
)
def test_authority_view_requires_verified_sharing_and_current_policy(authority, mode):
    intent = INTENT
    data = authority.preflight.return_value
    if mode in {"shared-mismatch", "shared-absent", "shared-valid"}:
        intent = intent.model_copy(update={"shared": True})
    if mode in {"shared-absent", "shared-valid"}:
        authority.installation.store.planning_remote = "origin"
    if mode == "shared-valid":
        data.views.shared = SimpleNamespace(
            status=identity.ContinuityStatus.VERIFIED, valid_tip=SNAPSHOT.revision
        )
        data.views.planning.observed_commit = "old-local"
    if mode == "failed-policy":
        data.outcome = LocalOutcome.REFUSED
    if mode == "no-tip":
        data.views.planning.observed_commit = None
    message = {
        "shared-mismatch": "anchored sharing mode",
        "failed-policy": "authority is unavailable",
        "shared-absent": "Verified shared identity",
        "no-tip": "planning tip is unavailable",
    }.get(mode)
    if message:
        with pytest.raises(identity.IdentityConflict, match=message):
            authority.client._view(intent)
        authority.repo.read_tree.assert_not_called()
    else:
        assert authority.client._view(intent) == VIEW
        authority.repo.read_tree.assert_called_once_with(SNAPSHOT.revision)


@pytest.mark.parametrize(
    ("name", "record", "message"),
    [
        (
            "reservation.json",
            identity.ReservationRecord(
                reservation=RESERVATION.model_copy(update={"key": "wrong"})
            ),
            "outside its prepared",
        ),
        ("owner.json", OWNER, "outside its immutable"),
        (
            "issue.json",
            RECORD.model_copy(
                update={
                    "result": IdentityResult(
                        reservation=RESERVATION, status="uncertain"
                    )
                }
            ),
            "outside its reservation",
        ),
        (
            "claim-1.json",
            CLAIM.model_copy(update={"generation": 2}),
            "invalid dispatch claim",
        ),
        (
            "claim-2.json",
            CLAIM.model_copy(
                update={
                    "generation": 2,
                    "prior": absence().model_copy(update={"fence_proof": None}),
                }
            ),
            "invalid dispatch claim",
        ),
    ],
)
def test_identity_records_are_bound_to_correct_semantic_path(name, record, message):
    with pytest.raises(ValueError, match=message):
        identity.validate_identity_record(
            f"{ROOT}/{name}", record.model_dump_json().encode()
        )


def setup_blobs(authority, blobs):
    authority.repo.scoped_tree_path_names.return_value = tuple(
        path for path in blobs if path.startswith(ROOT + "/")
    )
    authority.repo.read_blobs.side_effect = lambda _tree, paths: {
        path: blobs.get(path) for path in paths
    }


@pytest.mark.parametrize(
    "mode", ["no-reservation", "bad-predecessor", "owner-missing", "valid"]
)
def test_retained_state_needs_contiguous_claims_and_matching_issuer_owner(
    authority, mode
):
    blobs = {
        f"{ROOT}/reservation.json": identity.ReservationRecord(
            reservation=RESERVATION
        ).model_dump_json(),
        f"{ROOT}/claim-1.json": CLAIM.model_dump_json(),
        f"{ROOT}/graduated.json": b"not an identity dispatch record",
    }
    if mode == "no-reservation":
        del blobs[f"{ROOT}/reservation.json"]
    elif mode == "bad-predecessor":
        proposed = identity.DispatchClaim(
            key=RESERVATION.key,
            generation=2,
            token="second",
            prior=absence().model_copy(update={"claim": "not-first"}),
        )
        blobs[f"{ROOT}/claim-2.json"] = proposed.model_dump_json()
    else:
        blobs[f"{ROOT}/issue.json"] = RECORD.model_dump_json()
        if mode == "valid":
            blobs[identity._owner_path(ISSUE)] = OWNER.model_dump_json()
    setup_blobs(authority, blobs)
    if mode == "valid":
        assert authority.client._state(VIEW, RESERVATION.key) == identity._State(
            RESERVATION, CLAIM, RECORD
        )
        reads = authority.client.issued_reads(SNAPSHOT, RESERVATION, ISSUE)
        assert identity._owner_path(ISSUE) in reads
    else:
        with pytest.raises(
            identity.IdentityConflict,
            match="sequence is inconsistent|evidence is inconsistent|matching ownership",
        ):
            authority.client._state(VIEW, RESERVATION.key)


@pytest.mark.parametrize("mode", ["write-taken", "origin-changed"])
def test_identity_compare_and_swap_stops_before_mutation_on_stale_pins(
    authority, monkeypatch, mode
):
    path = f"{ROOT}/claim-1.json"
    origin = ReadExpectation(
        path=".aitm/stories/000/31/plan/expansion.json", digest=POLICY
    )
    setup_blobs(
        authority,
        {path: b"something already published"} if mode == "write-taken" else {},
    )
    mutate = Mock()
    monkeypatch.setattr(identity, "mutate", mutate)

    assert (
        authority.client._write(VIEW, path, CLAIM, CLAIM.token, origin_pin=origin)
        is False
    )

    mutate.assert_not_called()


@pytest.mark.parametrize("mode", ["permanent-story", "not-durable"])
def test_reservation_refuses_permanent_story_or_unverified_write_authority(
    authority, monkeypatch, mode
):
    setup_blobs(
        authority,
        {f"{ROOT}/graduated.json": b"landed"} if mode == "permanent-story" else {},
    )
    write = Mock(return_value=False)
    monkeypatch.setattr(authority.client, "_write", write)
    if mode == "permanent-story":
        message = "already has a permanent story"
    else:
        message = "semantic reservation has not been verified"
    with pytest.raises(identity.IdentityConflict, match=message):
        authority.client.reserve_identity(INTENT)
    assert write.call_count == int(mode == "not-durable")


@pytest.mark.parametrize(
    "mode",
    [
        "missing-observation",
        "wrong-claim",
        "missing-fence",
        "provider-refused",
        "confirmed",
    ],
)
def test_stopped_absence_requires_the_exact_enforced_provider_fence(authority, mode):
    observed = absence()
    if mode == "missing-observation":
        observed = None
    elif mode == "wrong-claim":
        observed = observed.model_copy(update={"claim": "other"})
    elif mode == "missing-fence":
        observed = observed.model_copy(update={"fence_proof": None})
    authority.provider.verify_sender_fence.return_value = mode == "confirmed"

    assert identity._qualified_stopped_absence(
        authority.provider, RESERVATION, CLAIM, observed
    ) is (mode == "confirmed")

    if mode in {"provider-refused", "confirmed"}:
        authority.provider.verify_sender_fence.assert_called_once_with(
            RESERVATION, CLAIM, "stopped"
        )
    else:
        authority.provider.verify_sender_fence.assert_not_called()


@pytest.mark.parametrize(
    "mode",
    [
        "bad-result",
        "missing-evidence",
        "bad-retained-claim",
        "lost-send",
        "unqualified-claim",
    ],
)
def test_issuer_results_are_reconciled_with_the_exact_durable_claim(
    authority, monkeypatch, mode
):
    client, repo, provider = authority.client, authority.repo, authority.provider
    if mode == "bad-result":
        provider.observe.return_value = absence().model_copy(
            update={"claim": "different"}
        )
        with pytest.raises(
            identity.IdentityConflict, match="observation does not match"
        ):
            client._observe(RESERVATION, CLAIM)
    elif mode == "missing-evidence":
        with pytest.raises(
            identity.IdentityConflict, match="requires provider evidence"
        ):
            client._retain_issue(ISSUED.model_copy(update={"evidence": ()}), CLAIM)
        repo.write_blob.assert_not_called()
    elif mode == "bad-retained-claim":
        repo.resolve_retained_ref.return_value = "retained-oid"
        repo.read_blob_object.return_value = RECORD.model_copy(
            update={"claim": "different"}
        ).model_dump_json()
        with pytest.raises(identity.IdentityConflict, match="evidence disagrees"):
            client._retained_observation(RESERVATION, CLAIM)
    else:
        monkeypatch.setattr(client, "_check_source", Mock())
        monkeypatch.setattr(expansion, "expansion_claim_pin", Mock(return_value=None))
        sender = Mock(return_value=mode == "lost-send")
        monkeypatch.setattr(client, "_write", sender)
        state = Mock(
            side_effect=[
                identity._State(RESERVATION, None, None),
                identity._State(RESERVATION, CLAIM, None),
            ]
        )
        monkeypatch.setattr(client, "_state", state)
        monkeypatch.setattr(
            identity, "uuid4", Mock(return_value=SimpleNamespace(hex=CLAIM.token))
        )
        provider.dispatch.side_effect = OSError("provider acknowledgement lost")

        result = client.dispatch_or_observe(RESERVATION)

        assert result.status == "uncertain"
        if mode == "lost-send":
            provider.dispatch.assert_called_once_with(RESERVATION, CLAIM)
            assert "acknowledgement was lost" in result.evidence[0]
        else:
            provider.dispatch.assert_not_called()
            assert "authority was not verified" in result.evidence[0]


def test_finalization_refuses_a_different_permanent_issue(authority, monkeypatch):
    monkeypatch.setattr(
        authority.client,
        "_state",
        Mock(return_value=identity._State(RESERVATION, CLAIM, RECORD)),
    )
    another = ISSUE.model_copy(update={"number": ISSUE.number + 1})
    with pytest.raises(identity.IdentityConflict, match="lacks authoritative issuance"):
        authority.client.issued_reads(SNAPSHOT, RESERVATION, another)


def test_cancel_rejects_an_unbound_reservation_without_provider_effects(authority):
    with pytest.raises(
        identity.IdentityConflict, match="does not match its prepared semantic source"
    ):
        authority.client.cancel(RESERVATION.model_copy(update={"key": "different"}))
    authority.provider.observe.assert_not_called()
    authority.provider.dispatch.assert_not_called()
    authority.preflight.assert_not_called()
