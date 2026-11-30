"""Prove the installed delivery fence through a lost Git target effect."""

from aitm_core.cli.evidence import handle as evidence_command
from aitm_core.cli.lifecycle import handle as lifecycle_command
from aitm_core.delivery import mutate
from aitm_core.delivery.reconcile import reconcile_delivery, target_tip
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.relationships import read_graph
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c41 import admitted_review
from tests.integration.test_c102 import REWORK


def test_uncertain_delivery_fences_mutation_until_exact_result_can_be_signed_off(
    tmp_path, monkeypatch
):
    authority, intent = admitted_review(
        tmp_path / "work",
        tmp_path / "planning.git",
        monkeypatch,
        workflow=PROFILE + REWORK,
    )
    repo = authority.workspace.repo
    args = (
        "16",
        "--binding",
        authority.binding,
        "--generation",
        str(authority.generation),
        "--session",
        authority.session,
    )
    apply_original = mutate._cas_target

    def lose_response_before_effect(*_):
        raise OSError("fixture missed the target acknowledgement")

    with monkeypatch.context() as fault:
        fault.setattr(mutate, "_cas_target", lose_response_before_effect)
        uncertain = mutate.execute_delivery(authority, intent)
    assert uncertain.status == "pending"
    assert target_tip(repo, intent.target.ref) == intent.previous_target
    assert reconcile_delivery(authority, intent).status == "pending"
    retained_claim = repo.tip()
    held = lifecycle_command(("abandon",), (*args, "--reason", "Competing close"))
    assert held.local == LocalOutcome.REFUSED, held
    assert repo.tip() == retained_claim

    # Complete the previously issued fixture effect, then recover through observation.
    apply_original(repo, intent)
    observed = reconcile_delivery(authority, intent)
    assert observed.status == "verified", observed
    assert observed.proof.result == intent.result
    delivery = repo.tip()
    denied = lifecycle_command(("demote",), (*args, "--reason", "New work"))
    assert denied.local == LocalOutcome.REFUSED, denied
    assert any("verified-delivery-mutation-fenced" in item for item in denied.evidence)
    assert repo.tip() == delivery

    retro = ".aitm/stories/000/16/retro/c103.md"
    file = repo.root / retro
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text("# Closeout\n\nThe reconciled result was verified.\n")
    done = evidence_command(
        ("signoff",), (*args, "--retro", retro, "--confidence", "4")
    )
    assert (done.local, done.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), done
    assert read_graph(repo, repo.tip()).stories[16].workflow_state.terminal
    assert target_tip(repo, intent.target.ref) == intent.result.commit
