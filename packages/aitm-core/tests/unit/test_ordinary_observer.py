"""The ordinary CLI can read one approved remote merge without any PR effects."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace as NS

import pytest

from aitm_core.delivery import observe
from aitm_core.delivery.observe import DeliveryObservation
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.ext import discovery
from aitm_core.models.common import RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.relationships import read_graph
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.store import fetch
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import DEFAULT, WORKFLOW, installation, settings_at
from tests.support.c41 import _seed_binding
from tests.support.replay import VERIFICATION
from tests.support.replay import replay_commands as replay_commands

from .test_c39_workflow import OrdinaryDeliveryRepository, retain_effective_fixture

REMOTE = "fixture-remote"


@pytest.fixture
def candidate(tmp_path, replay_commands, monkeypatch):
    repo = OrdinaryDeliveryRepository(tmp_path / "writer")
    replay_commands.register(repo)
    genesis = repo.genesis.revision
    config = (
        settings_at(genesis)
        .replace('trunk = "trunk"', 'trunk = "fixture-remote/trunk"')
        .replace('githost = "none"', 'githost = "github"')
        .replace("enabled = []", 'enabled = ["github"]')
    )
    base = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": config.encode(), WORKFLOW: PROFILE},
        "Policy",
    )
    repo.base = base
    repo.refs[DEFAULT] = base.revision
    anchor = replace(
        installation(repo, genesis), code_remote=REMOTE, code_remote_ref=DEFAULT
    )
    repo.refs[anchor.validated_code_ref] = base.revision

    def fresh(policy):
        return fetch.RefreshedViews(
            local=RefObservation(
                ref=DEFAULT, remote=REMOTE, observed_commit=base.revision
            ),
            planning=RefObservation(ref=repo.ref, observed_commit=repo.tip().revision),
            shared=None,
            code_freshness=fetch.Freshness.FRESH,
        )

    monkeypatch.setattr(fetch, "refresh_refs", fresh)
    policy = preflight_policy(anchor).policy
    assert policy
    _record_installation(anchor, policy.revision)
    target = DeliveryTarget(repository=anchor.code_repository, ref=DEFAULT)
    binding = _seed_binding(repo, anchor, target, policy)
    change = {"delivery.md": b"reviewed bytes\n"}
    head = repo.create_commit(base, change, "Source")
    repo.refs[VERIFICATION] = head.revision
    tip = repo.create_commit(base, {"target.md": b"prior\n"}, "Previous target")
    merge = repo.create_commit(tip, change, "Manual merge")
    repo.merge_parents[merge.revision] = head.revision
    reviewed = CodeReviewSource(
        kind="code",
        repository=target.repository,
        scope=target.ref,
        base=tip.revision,
        head=head.revision,
        tree=head.tree,
        input_manifest=sha256(b"qualified capture").hexdigest(),
    )
    retain_effective_fixture(repo, binding, reviewed, policy)
    args = (
        "deliver",
        "--story",
        "16",
        "--review",
        "review",
        "--merge-base",
        base.revision,
        "--method",
        "merge",
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    monkeypatch.setattr(
        observe,
        "_local_observation",
        lambda *_: pytest.fail("unexpected local fallback"),
    )
    return NS(
        repo=repo,
        command=lambda method="merge": replay_commands.cli(
            repo.root, *(method if v == "merge" else v for v in args)
        ),
        reviewed=reviewed,
        merge=merge,
        observation=DeliveryObservation(
            target=target,
            previous=tip.revision,
            result=merge.revision,
            method="merge",
            authority=REMOTE,
            proof_refs=("fixture:PR-1", "fixture:review", "fixture:CI"),
        ),
    )


def test_default_ordinary_delivery(candidate, monkeypatch):
    reads = []

    class Runtime:
        def resolve(self, *args):
            pytest.fail("managed operation")

        def observe_ordinary_merge(self, request):
            from aitm_core.delivery.remote import OrdinaryMergeReceipt

            assert request.inputs.review.reviewed == candidate.reviewed
            reads.append(request)
            return OrdinaryMergeReceipt(
                operation_id=request.operation_id, observation=candidate.observation
            )

    registration = NS(managed_lifecycle=NS(factory=lambda *_: Runtime()))
    monkeypatch.setattr(
        discovery,
        "discover_installed",
        lambda _: NS(extension_status=lambda _: NS(registration=registration)),
    )
    result = candidate.command()
    assert result["local"] == "completed", result["evidence"]
    assert len(reads) >= 2 and reads[0] == reads[-1]
    repo = candidate.repo
    landed = repo.tip()
    (row,) = (
        read_graph(repo, landed)
        .states[16]
        .domains["evidence"]
        .facts["core.delivery.verified"]
    )
    path = delivery_proof_path(16, row.payload.receipt_digest)
    proof = read_delivery_proof(
        repo.read_blobs(landed.tree, (path,))[path], row.payload
    )
    assert proof.result.commit == candidate.merge.revision
    assert proof.proof_refs == candidate.observation.proof_refs


@pytest.mark.parametrize(
    "case",
    [
        "no_observer",
        "bad_pin",
        "foreign",
        "withdrawn",
        "drift",
        "error",
        "wrong_type",
        "malformed",
        "wrong_tip",
        "wrong_target",
        "wrong_method",
        "changed_request",
    ],
)
def test_no_remote_evidence_retained(candidate, monkeypatch, case):
    calls = []

    class Runtime:
        def resolve(self, *args):
            pytest.fail("managed operation")

        def observe_ordinary_merge(self, request):
            from aitm_core.delivery.remote import OrdinaryMergeReceipt

            calls.append(request)
            pin = request.operation_id
            obs = candidate.observation
            if case == "withdrawn" and len(calls) > 1:
                return None
            if case == "drift" and len(calls) > 1:
                obs = obs.model_copy(update={"proof_refs": ("different",)})
            if case == "error":
                raise RuntimeError("secret-marker")
            if case == "bad_pin":
                pin = "a" * 64
            if case == "wrong_type":
                return NS(operation_id=pin, observation=obs)
            if case == "malformed":
                obs = obs.model_copy(update={"proof_refs": ()})
            if case == "foreign":
                obs = obs.model_copy(update={"authority": "elsewhere"})
            if case == "wrong_method":
                obs = obs.model_copy(update={"method": "fast-forward"})
            if case == "wrong_tip":
                obs = obs.model_copy(update={"previous": "9" * 40})
            if case == "wrong_target":
                obs = obs.model_copy(
                    update={
                        "target": obs.target.model_copy(
                            update={"ref": "refs/heads/other"}
                        )
                    }
                )
            if case == "changed_request":
                object.__setattr__(request, "session", "other")
            return OrdinaryMergeReceipt(operation_id=pin, observation=obs)

    if case == "no_observer":
        del Runtime.observe_ordinary_merge
    registration = NS(managed_lifecycle=NS(factory=lambda *_: Runtime()))
    monkeypatch.setattr(
        discovery,
        "discover_installed",
        lambda _: NS(extension_status=lambda _: NS(registration=registration)),
    )
    before = candidate.repo.tip()
    result = candidate.command()
    assert result["local"] != "completed" and "secret-marker" not in str(result)
    assert candidate.repo.tip() == before
    assert len(calls) >= (
        2 if case in ("withdrawn", "drift") else 0 if case == "no_observer" else 1
    )


def test_generic_phase_rejects_observer_before_runtime():
    from aitm_core.managed.lifecycle_runtime import (
        HostedPhaseRequest,
        InstalledManagedRuntime,
    )

    runtime = NS(resolve_hosted_phase=lambda _: pytest.fail("unexpected generic phase"))
    assert (
        InstalledManagedRuntime(object(), runtime).resolve_hosted_phase(
            HostedPhaseRequest("delivery.observe", 16, "binding", 2, "actor")
        )
        is None
    )


@pytest.mark.parametrize(
    "mode", ["fast-forward", "no-runtime", "stale", "foreign-installation"]
)
def test_unauthorized_observer_resolution(candidate, monkeypatch, mode):
    from aitm_core.delivery import remote
    from aitm_core.managed.lifecycle_runtime import InstalledManagedRuntime

    def select(installation, checked):
        if mode == "no-runtime":
            return None
        if mode == "foreign-installation":
            return InstalledManagedRuntime(
                object(),
                NS(observe_ordinary_merge=lambda _: pytest.fail("foreign runtime")),
            )
        pytest.fail("unexpected runtime lookup")

    monkeypatch.setattr(remote, "select_installed_managed_runtime", select)
    if mode == "stale":
        refresh = fetch.refresh_refs
        monkeypatch.setattr(
            fetch,
            "refresh_refs",
            lambda policy: refresh(policy).model_copy(
                update={"code_freshness": fetch.Freshness.STALE}
            ),
        )
    before = candidate.repo.tip()
    result = candidate.command("fast-forward" if mode == "fast-forward" else "merge")
    assert result["local"] != "completed"
    assert candidate.repo.tip() == before


@pytest.mark.parametrize("substitution", ["target", "remote", "lease"])
def test_scope_change_before_read_never_reaches_provider(
    candidate, monkeypatch, substitution
):
    from aitm_core.delivery import record, remote
    from aitm_core.reviews.activation import ReviewAuthority

    def unexpected(*_):
        pytest.fail("observer was resolved outside the reviewed scope")

    def redirected(repo, inputs, *, remote, observer):
        target = inputs.target
        if substitution == "target":
            target = target.model_copy(update={"ref": "refs/heads/other"})
        elif substitution == "remote":
            remote = "other"
        else:
            monkeypatch.setattr(ReviewAuthority, "require", lambda _: object())
        return observe.observe_delivery(
            repo, inputs, remote=remote, observer=lambda *_: observer(target, remote)
        )

    monkeypatch.setattr(record, "observe_delivery", redirected)
    monkeypatch.setattr(remote, "select_installed_managed_runtime", unexpected)
    before = candidate.repo.tip()
    result = candidate.command()
    assert result["local"] == "unavailable"
    assert candidate.repo.tip() == before
