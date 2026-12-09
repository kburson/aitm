"""Fence staged implementation holders before exposing a local lease."""

from types import SimpleNamespace

import pytest

from aitm_core.models.binding import StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.store import binding_history as history
from aitm_core.store.fetch import Freshness
from aitm_core.store.publication import PublicationStatus
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict


@pytest.fixture
def staged_claim(monkeypatch):
    snap = SimpleNamespace(revision="pinned-planning", tree="pinned-tree")
    repo = SimpleNamespace(
        tip=lambda: snap,
        read_tree=lambda _: snap,
        read_blobs=lambda _, paths: dict.fromkeys(paths, b"handoff\n"),
    )
    installation = SimpleNamespace(store=SimpleNamespace(planning_remote=None))
    basis = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(source=SimpleNamespace(digest="policy")),
        views=SimpleNamespace(
            code_freshness=Freshness.FRESH,
            planning=SimpleNamespace(observed_commit=snap.revision),
            shared=None,
        ),
    )
    binding = SimpleNamespace(
        scope=StoryRef(story=16),
        attempt="a1",
        generation=2,
        identity="staged-holder",
        branch="refs/heads/work",
        source=SimpleNamespace(commit="pinned-source"),
        planning=SimpleNamespace(commit=snap.revision),
    )
    operation = SimpleNamespace(
        operation_id="staged-claim",
        policy_digest=basis.policy.source.digest,
        change=SimpleNamespace(events=[SimpleNamespace(records=[b"handoff"])]),
    )
    workspace = SimpleNamespace(
        repo=repo,
        installation=installation,
        _observe=lambda _: pytest.fail("unverified holder was observed"),
        persist=lambda _: pytest.fail("unverified holder was persisted"),
    )
    publisher = SimpleNamespace(
        record=lambda *_: object(),
        publish=lambda _: pytest.fail("unqualified claim reached publication"),
    )
    monkeypatch.setattr(history, "Publisher", lambda _: publisher)
    monkeypatch.setattr(history, "preflight_policy", lambda _: basis)
    monkeypatch.setattr(history, "fold", lambda *_: object())
    monkeypatch.setattr(history, "current_attempt", lambda _: None)
    monkeypatch.setattr(history, "_direct_ref", lambda *_: "branch-tip")
    monkeypatch.setattr(history, "_is_ancestor", lambda *_: True)
    claim = SimpleNamespace(operation=operation, binding=binding, prior=None)
    return workspace, claim, basis, publisher


@pytest.mark.parametrize(
    ("case", "error", "reason"),
    [
        ("stale basis", AuthorityUnavailable, "current planning basis"),
        ("missing retained story", AuthorityUnavailable, "requires a retained story"),
        ("existing holder", BindingConflict, "unclaimed attempt authority"),
    ],
)
def test_prepare_claim_refuses_an_unqualified_handoff(
    case, error, reason, staged_claim, monkeypatch
):
    workspace, claim, basis, _ = staged_claim
    if case == "stale basis":
        basis.views.planning.observed_commit = "advanced-planning"
    elif case == "missing retained story":
        workspace.repo.read_blobs = lambda _, paths: dict.fromkeys(paths)
    else:
        monkeypatch.setattr(
            history, "current_attempt", lambda _: SimpleNamespace(closed=False)
        )
        monkeypatch.setattr(history, "fold", lambda *_: SimpleNamespace(domains={}))
    with pytest.raises(error, match=reason):
        history.prepare_claim(
            workspace, object(), claim.binding, None, "new-claim", None
        )


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("changed policy", "policy is no longer current"),
        ("failed local commit", "The local write was rejected"),
        ("pending publication", "awaits verified publication"),
        ("missing exact handoff", "exact session handoff is absent"),
        ("replaced attempt", "handoff is no longer current"),
        ("diverged source", "branch no longer retains its source"),
    ],
)
def test_complete_claim_does_not_publish_local_lease_without_current_authority(
    case, reason, staged_claim, monkeypatch
):
    workspace, claim, basis, publisher = staged_claim
    if case == "changed policy":
        basis.policy.source.digest = "new-policy"
    elif case == "failed local commit":
        publisher.record = lambda *_: None
        monkeypatch.setattr(
            history,
            "mutate",
            lambda *_, **__: SimpleNamespace(
                command=SimpleNamespace(local=LocalOutcome.CONFLICT),
                reason="The local write was rejected",
            ),
        )
    elif case == "pending publication":
        workspace.installation.store.planning_remote = "fixture-remote"

        def publish(identity):
            assert identity == claim.operation.operation_id
            return SimpleNamespace(status=PublicationStatus.PENDING, shared_tip=None)

        publisher.publish = publish
    elif case == "missing exact handoff":
        workspace.repo.read_blobs = lambda _, paths: dict.fromkeys(
            paths, b"other handoff\n"
        )
    elif case == "replaced attempt":
        claim.prior = SimpleNamespace(attempt=claim.binding.attempt)
    else:
        monkeypatch.setattr(history, "_is_ancestor", lambda *_: False)
    with pytest.raises(AuthorityUnavailable, match=reason):
        history.complete_claim(workspace, claim)


def test_complete_claim_rechecks_exact_ref_after_publication_then_exposes_lease(
    staged_claim,
):
    workspace, claim, _, publisher = staged_claim
    workspace.installation.store.planning_remote = "fixture-remote"
    reads, access = [], []

    def read(revision):
        reads.append(revision)
        return workspace.repo.tip()

    def publish(identity):
        assert identity == claim.operation.operation_id
        return SimpleNamespace(
            status=PublicationStatus.PUBLISHED, shared_tip="shared-tip"
        )

    publisher.publish = publish
    workspace.repo.read_tree = read
    workspace._observe = lambda binding: access.append(("observe", binding))
    workspace.persist = lambda binding: access.append(("persist", binding))
    assert history.complete_claim(workspace, claim) is claim.binding
    assert reads == ["shared-tip"]
    assert access == [("observe", claim.binding), ("persist", claim.binding)]


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("foreign authority", "belongs to another authority"),
        ("missing local receipt", "missing from planning"),
        ("missing shared receipt", "missing from shared planning"),
        ("superseded committed holder", "handoff is no longer current"),
    ],
)
def test_deliverable_claim_readback_cannot_republish_or_activate_stale_receipt(
    case, reason, staged_claim, monkeypatch
):
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.store import deliverable_binding

    workspace, claim, _, publisher = staged_claim
    claim.binding.purpose = BindingPurpose.DELIVERABLE
    claim.binding.anchor = workspace.installation.store
    workspace.installation.store.store_uuid = "fixture-store"
    workspace.repo.ref = "refs/heads/records"

    def observe_source(installation, source, *, checked):
        assert installation is workspace.installation
        return source

    monkeypatch.setattr(
        deliverable_binding, "observe_deliverable_source", observe_source
    )
    monkeypatch.setattr(
        history,
        "mutate",
        lambda *_args, **_kwargs: pytest.fail("readback mutated planning"),
    )
    if case == "foreign authority":
        claim.binding.anchor = object()
    elif case == "missing local receipt":
        publisher.record = lambda *_: None
    elif case == "missing shared receipt":
        workspace.installation.store.planning_remote = "fixture-remote"
    else:
        monkeypatch.setattr(
            history, "qualify_deliverable_holder", lambda *_args, **_kwargs: False
        )
    with pytest.raises(AuthorityUnavailable, match=reason):
        history.complete_claim(
            workspace, claim, activate=case == "superseded committed holder"
        )
