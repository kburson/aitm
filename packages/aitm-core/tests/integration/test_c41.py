"""The managed delivery boundary commits once and reconciles actual Git effects."""

from dataclasses import replace

from aitm_core.cli.deliver import handle as deliver
from aitm_core.cli.lifecycle import handle as transition
from aitm_core.delivery import mutate
from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.reconcile import _fenced, reconcile_delivery
from aitm_core.delivery.record import _effective
from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.reviews.activation import ReviewAuthority, _load
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import (
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c32 import bind_attempt
from tests.integration.test_c42 import (
    publish_fixture,
    seed_activated_review,
    seed_managed_run,
)
from tests.support.c07 import installation, settings_at


def admitted_review(
    root, shared, monkeypatch, *, workflow=PROFILE, seed_attempt=None, findings=()
):
    root.mkdir()
    shared.mkdir()
    git(root, "init", "-q", "-b", "trunk")
    git(shared, "init", "-q", "--bare")
    identify(root)
    genesis = empty_planning_root(root)
    git(root, "update-ref", PLANNING, genesis)
    git(root, "remote", "add", "planning-origin", str(shared))
    settings = settings_at(genesis).replace(
        'branch = "records"', 'branch = "records"\nremote = "planning-origin"'
    )
    commit_file(root, ".aitm.toml", settings.encode())
    base = commit_file(root, WORKFLOW, workflow)
    repo = Repository(root, PLANNING)
    anchor = installation(repo, genesis)
    anchor = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": "planning-origin"}),
    )
    target = DeliveryTarget(repository=anchor.code_repository, ref="refs/heads/trunk")

    def share():
        git(root, "push", "-q", "planning-origin", f"{PLANNING}:{PLANNING}")

    def advance(path, raw):
        snapshot = publish_fixture(repo, repo.tip(), {path: raw}, "fixture-init")
        share()
        return snapshot.revision

    _, binding = bind_attempt(
        anchor, base, advance, delivery_target=target.model_dump(), workflow=workflow
    )
    git(root, "switch", "-q", "verification")
    head = commit_file(root, "feature.md", b"reviewed bytes\n")
    source = SourceSnapshot(commit=head, tree=repo.read_tree(head).tree)
    share()
    monkeypatch.chdir(root)
    policy = preflight_policy(anchor).policy
    if seed_attempt is not None:
        seed_attempt(repo, binding, policy)
        share()
    manifest, execution = seed_managed_run(repo, binding, source, policy)
    share()

    def fixture_guard(call):
        assert call.identifier == "core.dev.review-candidate-current"
        return GuardDecision("pass", "explicit-fixture-c76")

    coordinates = (
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    entered = transition(
        ("promote",),
        ("16", *coordinates),
        ports=ServicePorts(story_exit_guards=fixture_guard),
    )
    assert entered.local == LocalOutcome.COMPLETED, entered
    seed_activated_review(
        repo, binding, policy, manifest, execution, target, base, findings=findings
    )
    share()

    def grant(intent):
        return TargetMutationGrant(
            intent=intent.digest,
            authorization="fixture-owner",
            proof_refs=("fixture-grant",),
        )

    authority = ReviewAuthority(
        Workspace(anchor),
        16,
        binding.identity,
        binding.generation,
        binding.session,
        ServicePorts(delivery_mutation_authority=grant),
    )
    intent = DeliveryIntent(
        review=_effective(_load(authority), "pass"),
        target=target,
        method="fast-forward",
        previous_target=base,
        merge_base=base,
        result=source,
    )
    return authority, intent


def test_git_managed_delivery_recovers_single_effect_and_fences_interference(
    tmp_path, monkeypatch
):
    actual_cas = mutate._cas_target
    for interference in (False, True):
        case = tmp_path / ("interference" if interference else "lost-ack")
        case.mkdir()
        root, shared = case / "code", case / "planning.git"
        authority, intent = admitted_review(root, shared, monkeypatch)
        racer = case / "racer"
        git(
            root,
            "worktree",
            "add",
            "-q",
            "--detach",
            str(racer),
            intent.previous_target,
        )
        untouched = racer / "untracked.txt"
        untouched.write_bytes(b"preserve this\n")
        calls = []
        intent_file = case / "managed-intent.json"
        intent_file.write_bytes(intent.content)
        arguments = (
            "--story",
            "16",
            "--binding",
            authority.binding,
            "--generation",
            str(authority.generation),
            "--session",
            authority.session,
        )
        if not interference:
            git(racer, "switch", "-q", "trunk")
            unavailable = deliver(
                ("deliver",),
                (*arguments, "--managed-intent", str(intent_file)),
                ports=authority.ports,
            )
            assert unavailable.local == LocalOutcome.CONFLICT
            snapshot = authority.workspace.repo.tip()
            assert (
                authority.workspace.repo.read_blobs(
                    snapshot.tree, (intent.manifest_path,)
                )[intent.manifest_path]
                is None
            )
            git(racer, "switch", "-q", "--detach", intent.previous_target)

        def dispatched(repo, proposed):
            calls.append(proposed)
            snapshot = repo.tip()
            raw = repo.read_blobs(snapshot.tree, (intent.manifest_path,))[
                intent.manifest_path
            ]
            assert DeliveryClaim.model_validate_json(raw).intent == intent
            assert git(shared, "rev-parse", PLANNING) == snapshot.revision
            assert git(root, "rev-parse", intent.target.ref) == intent.previous_target
            actual_cas(repo, proposed)
            if interference:
                git(racer, "switch", "-q", "trunk")
            else:
                raise OSError("target CAS acknowledgement lost")

        monkeypatch.setattr(mutate, "_cas_target", dispatched)
        initially = deliver(
            ("deliver",),
            (*arguments, "--managed-intent", str(intent_file)),
            ports=authority.ports,
        )
        assert initially.local == (
            LocalOutcome.CONFLICT if interference else LocalOutcome.UNAVAILABLE
        ), initially
        assert git(root, "rev-parse", intent.target.ref) == intent.result.commit

        def duplicate(*_args):
            raise AssertionError(
                "a previously admitted claim must never dispatch twice"
            )

        monkeypatch.setattr(mutate, "_cas_target", duplicate)
        if not interference:
            git(racer, "switch", "-q", "trunk")
            latest = commit_file(racer, "later.md", b"later ordinary advancement\n")
        else:
            latest = intent.result.commit

        recovered = reconcile_delivery(authority, intent)
        repeated = mutate.execute_delivery(authority, intent)
        expected = "historical" if interference else "verified"
        assert recovered.status == repeated.status == expected, (recovered, repeated)
        assert recovered.proof == repeated.proof
        assert recovered.proof.result == intent.result
        assert recovered.proof.previous_target == intent.previous_target
        assert recovered.proof.authority == "managed-git"
        view = _load(authority)
        effective = view.evidence.facts.get("core.delivery.verified", ())
        assert len(effective) == (0 if interference else 1)
        assert _fenced(view.repo, intent.target.ref) is interference
        if not interference:
            assert recovered.planning.command.publication == PublicationOutcome.VERIFIED
            assert git(shared, "rev-parse", PLANNING) == view.snapshot.revision
        assert calls == [intent]
        assert git(root, "rev-parse", intent.target.ref) == latest
        assert git(root, "rev-parse", "verification") == intent.result.commit
        assert untouched.read_bytes() == b"preserve this\n"
