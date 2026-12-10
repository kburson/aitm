"""Prove the installed delivery fence through a seeded lost Git target effect."""

import pytest

from aitm_core.cli.evidence import handle as evidence_command
from aitm_core.cli.lifecycle import handle as lifecycle_command
from aitm_core.delivery import mutate
from aitm_core.delivery.reconcile import reconcile_delivery, target_tip
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.relationships import read_graph
from aitm_core.services import ServicePorts
from aitm_core.store.workspace import AuthorityUnavailable, BindRequest
from tests.integration.test_c28 import PROFILE
from tests.support.c41 import delivery_boundary as delivery_boundary
from tests.unit.test_c102_workflow import REWORK


def test_uncertain_delivery_fences_mutation_until_exact_result_can_be_signed_off(
    delivery, monkeypatch
):
    boundary = delivery(profile=PROFILE + REWORK)
    repo, authority, intent = boundary.repo, boundary.authority, boundary.intent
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
    prior = authority.require()
    branch = "refs/heads/competing-work"
    fresh = BindRequest(
        authority.workspace.installation,
        StoryRef(story=16),
        BindingPurpose.IMPLEMENTATION,
        "successor",
        attempt="competing-attempt",
        branch=branch,
        source=prior.source,
        branch_mode="scrap",
    )
    with pytest.raises(AuthorityUnavailable, match="delivery-observation-unresolved"):
        authority.workspace.recover_binding(fresh, prior.identity, prior.generation)
    assert target_tip(repo, branch) is None
    assert repo.tip() == retained_claim

    # Complete the previously issued fixture effect, then recover through observation.
    apply_original(repo, intent)
    observed = reconcile_delivery(authority, intent)
    assert observed.status == "verified", observed
    assert observed.proof.result == intent.result
    delivery = repo.tip()
    denied = lifecycle_command(
        ("demote",), (*args, "--reason", "New work"), ports=ServicePorts()
    )
    assert denied.local == LocalOutcome.REFUSED, denied
    assert any("verified-delivery-mutation-fenced" in item for item in denied.evidence)
    assert repo.tip() == delivery

    retro = ".aitm/stories/000/16/retro/c103.md"
    file = repo.root / retro
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text("# Closeout\n\nThe reconciled result was verified.\n")
    done = evidence_command(
        ("signoff",),
        (*args, "--retro", retro, "--confidence", "4"),
        ports=ServicePorts(),
    )
    assert (done.local, done.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), done
    assert read_graph(repo, repo.tip()).stories[16].workflow_state.terminal
    assert target_tip(repo, intent.target.ref) == intent.result.commit
