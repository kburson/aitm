"""Check single-effect managed delivery through seeded Git observations."""

from json import loads

import pytest

from aitm_core.delivery import mutate
from aitm_core.delivery.reconcile import _fenced, reconcile_delivery
from aitm_core.delivery.record import delivery_proof_path
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.reviews.activation import _load
from aitm_core.store.gate import RefIdentity, _receipt_path
from tests.support.c41 import delivery_boundary as delivery_boundary


@pytest.mark.parametrize("failure", ["lost-ack", "interference"])
def test_managed_delivery_recovers_single_effect(delivery, failure):
    boundary = delivery(failure)
    repo, authority, intent = boundary.repo, boundary.authority, boundary.intent
    planning_before = repo.shared
    if failure == "lost-ack":
        repo.target_checked_out = True
        unavailable = boundary.deliver()
        assert unavailable.local == LocalOutcome.CONFLICT
        assert any("checked out" in evidence for evidence in unavailable.evidence)
        assert repo.tip() == repo.shared == planning_before
        assert repo.read_blobs(repo.tip().tree, (intent.manifest_path,)) == {
            intent.manifest_path: None
        }
        assert repo.code.revision == intent.previous_target
        assert repo.target_updates == []
        repo.target_checked_out = False

    initially = boundary.deliver()
    assert repo.code.revision == intent.result.commit
    assert repo.shared == repo.tip()
    assert repo.parent(repo.shared) == planning_before.revision
    assert (repo.shared.revision, planning_before.revision) == repo.lease_attempts[-1]
    admitted = repo.shared
    pushes = tuple(repo.lease_attempts)
    if failure == "lost-ack":
        assert initially.local == LocalOutcome.UNAVAILABLE
        assert "target CAS acknowledgement lost" in initially.evidence
        repo.advance_ordinary()
        expected_status = "verified"
        latest = repo.later.revision
    else:
        assert initially.local == LocalOutcome.CONFLICT
        assert any("external checkout" in evidence for evidence in initially.evidence)
        expected_status = "historical"
        latest = intent.result.commit

    recovered = reconcile_delivery(authority, intent)
    after = repo.shared
    repeated = mutate.execute_delivery(authority, intent)
    assert recovered.status == repeated.status == expected_status
    proof = recovered.proof
    assert proof == repeated.proof
    assert proof is not None
    assert proof.result == intent.result
    assert proof.previous_target == intent.previous_target
    assert proof.authority == "managed-git"
    assert proof.ordered_parents == (intent.previous_target,)
    view = _load(authority)
    effective = view.evidence.facts.get("core.delivery.verified", ())
    path = delivery_proof_path(view.story, proof.digest)
    retained = repo.read_blobs(repo.shared.tree, (path,))[path]
    fenced = _fenced(repo, intent.target.ref)
    if failure == "lost-ack":
        assert recovered.planning.command.publication == PublicationOutcome.VERIFIED
        assert len(effective) == 1
        assert effective[0].payload.receipt_digest == proof.digest
        assert retained == proof.content
        assert repo.shared == view.snapshot == after
        assert repo.parent(after) == admitted.revision
        assert tuple(repo.lease_attempts) == (
            *pushes,
            (after.revision, admitted.revision),
        )
        assert not fenced
        assert not repo.recovery_refs
    else:
        assert effective == ()
        assert retained is None
        assert repo.shared == view.snapshot == admitted == after
        assert tuple(repo.lease_attempts) == pushes
        assert fenced
        receipt_path = _receipt_path(repo.root / "aitm", RefIdentity(intent.target.ref))
        receipt = loads(receipt_path.read_bytes())
        assert receipt["schema"] == "aitm.checkout-fence/v1"
        assert receipt["ref"] == intent.target.ref
        assert receipt["old"] == intent.previous_target
        assert receipt["observed"] == receipt["candidate"] == intent.result.commit
        assert receipt["worktrees"] == [str(repo.racer)]
        old, observed = receipt["recovery_refs"]
        assert repo.recovery_refs == {
            old: intent.previous_target,
            observed: intent.result.commit,
        }

    assert repo.target_updates == [
        (intent.target.ref, intent.result.commit, intent.previous_target)
    ]
    [effect] = [
        row for row in repo.reflog if row[1] == f"aitm-managed-delivery:{intent.digest}"
    ]
    assert effect[0] == intent.result.commit
    assert repo.code.revision == latest
    assert repo.outbound[authority.require().branch] == intent.result.commit
    assert boundary.untouched.read_bytes() == b"preserve this\n"
