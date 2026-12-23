"""Check installation adoption and bootstrap replacement through fake authority ports."""

from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.services import ServicePorts
from aitm_core.setup import adoption

REQUEST = adoption.InitRequest(Path("/repo"), "trunk")
OLD_CODE, NEW_CODE, OLD_TIP, NEW_TIP = ("a" * 40, "b" * 40, "c" * 40, "d" * 40)
CODE_REF = "refs/heads/trunk"


def anchor(branch, remote=None):
    return StoreAnchor(
        store_uuid="local",
        code_default_ref=CODE_REF,
        planning_ref=f"refs/heads/{branch}",
        planning_remote=remote,
        root_commit=OLD_TIP,
    )


@pytest.fixture
def authority(monkeypatch, tmp_path):
    repo = Mock(ref="refs/heads/planning")
    repo.read_tree.return_value = SimpleNamespace(tree="tree")
    repo.tip.return_value = SimpleNamespace(revision=OLD_TIP)
    candidate_repo = Mock(ref="refs/heads/replacement")
    candidate_repo.common_directory.return_value = tmp_path
    candidate_repo.tip.return_value = SimpleNamespace(revision=NEW_TIP)
    current = SimpleNamespace(
        repository=repo, store=anchor("planning"), code_remote=None, issuer="current"
    )
    candidate = SimpleNamespace(
        repository=candidate_repo, store=anchor("replacement"), issuer="current"
    )
    fetch = Mock()
    accepted = Mock(return_value=(current, OLD_CODE))
    code = Mock(return_value=(NEW_CODE, CODE_REF, fetch))
    config = Mock()
    config.model_validate.return_value = SimpleNamespace(
        workflow=SimpleNamespace(file="workflow")
    )
    workflow = SimpleNamespace(content=b"")
    document = Mock(return_value=workflow)
    policy = Mock(
        return_value=SimpleNamespace(
            workflow=workflow,
            config=SimpleNamespace(
                enforcement=SimpleNamespace(planning_protection="required")
            ),
        )
    )
    history = Mock(return_value=SimpleNamespace(outcome=LocalOutcome.COMPLETED))
    ancestor = Mock(return_value=True)
    persist = Mock()
    clean = Mock()
    ref = Mock(return_value=NEW_CODE)
    worktrees = Mock(return_value=[])
    transport = Mock()
    monkeypatch.setattr(adoption, "Repository", Mock(return_value=repo))
    monkeypatch.setattr(adoption, "_active_installation", accepted)
    monkeypatch.setattr(
        adoption, "_branch", lambda _repository, branch: f"refs/heads/{branch}"
    )
    monkeypatch.setattr(adoption, "ref_gate", lambda *_args: nullcontext())
    monkeypatch.setattr(adoption, "_code_candidate", code)
    monkeypatch.setattr(adoption, "_is_ancestor", ancestor)
    monkeypatch.setattr(adoption, "CommittedConfig", config)
    monkeypatch.setattr(adoption, "_committed_file", document)
    monkeypatch.setattr(
        adoption, "require_config", lambda r, t: document(r, t, ".aitm.toml")
    )
    monkeypatch.setattr(adoption, "_from_config", Mock(return_value=candidate))
    monkeypatch.setattr(adoption, "_load_policy", policy)
    monkeypatch.setattr(adoption, "validate_history", history)
    monkeypatch.setattr(adoption, "_check_installed_tip", Mock())
    monkeypatch.setattr(adoption, "_fetch", transport)
    monkeypatch.setattr(adoption, "_drop_candidate", clean)
    monkeypatch.setattr(adoption, "_record_installation", persist)
    monkeypatch.setattr(adoption, "_direct_ref", ref)
    monkeypatch.setattr(adoption, "_worktrees", worktrees)
    return SimpleNamespace(
        repo=repo,
        candidate=candidate,
        current=current,
        document=document,
        accepted=accepted,
        policy=policy,
        history=history,
        ancestor=ancestor,
        persist=persist,
        clean=clean,
        ref=ref,
        code=code,
        fetch=fetch,
        worktrees=worktrees,
        transport=transport,
    )


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("wrong-default", "established code default"),
        ("raced-installation", "Another installation change"),
        ("invalid-code-history", "extend the accepted code history"),
        ("checked-out", "planning ref is checked out"),
        ("invalid-planning", "failed planning validation"),
        ("remote-mismatch", "exact shared and local planning tips"),
        ("history-loss", "retain every issued ID"),
        ("issuer-unverified", "verified provider continuity"),
        ("workflow-unverified", "verified C98 cutover"),
        ("ref-drift", "code default moved"),
    ],
)
def test_adoption_refuses_unverified_continuity_before_publishing(
    authority, mode, message
):
    request = REQUEST
    if mode == "wrong-default":
        request = replace(request, default_branch="other")
    elif mode == "raced-installation":
        authority.accepted.side_effect = [
            (authority.current, OLD_CODE),
            (authority.current, NEW_CODE),
        ]
    elif mode == "invalid-code-history":
        authority.ancestor.return_value = False
    elif mode == "checked-out":
        authority.worktrees.return_value = [Path("/other-checkout")]
    elif mode == "invalid-planning":
        authority.history.return_value = SimpleNamespace(
            outcome=LocalOutcome.UNAVAILABLE, reason="failed planning validation"
        )
    elif mode == "remote-mismatch":
        authority.current.store = anchor("planning", "origin")
        authority.transport.return_value = SimpleNamespace(observation=None)
    elif mode == "history-loss":
        authority.ancestor.side_effect = [True, False]
    elif mode == "issuer-unverified":
        authority.candidate.issuer = "next"
    elif mode == "workflow-unverified":
        authority.policy.return_value.workflow = object()
    elif mode == "ref-drift":
        authority.ref.return_value = OLD_CODE

    with pytest.raises(ValueError, match=message):
        adoption.reconfigure(adoption.AdoptionProposal(request))

    authority.persist.assert_not_called()
    if mode in {"wrong-default", "raced-installation"}:
        authority.code.assert_not_called()
        authority.clean.assert_not_called()
    elif mode == "remote-mismatch":
        assert [record.args[1] for record in authority.clean.call_args_list] == [
            authority.transport.return_value,
            authority.fetch,
        ]
    else:
        authority.clean.assert_called_once_with(authority.repo, authority.fetch)


def test_adoption_binds_issuer_workflow_and_verified_retained_history(authority):
    authority.candidate.issuer = "next"
    authority.candidate.store = anchor("replacement", "origin")
    authority.transport.return_value = SimpleNamespace(
        observation=SimpleNamespace(observed_commit=NEW_TIP)
    )
    authority.policy.return_value.workflow = object()
    continuity = Mock(return_value=True)
    reconcile = Mock(return_value=True)
    ports = ServicePorts(
        init_provider=SimpleNamespace(verify_adoption=continuity),
        workflow_cutover=SimpleNamespace(reconcile=reconcile),
    )

    result = adoption.reconfigure(adoption.AdoptionProposal(REQUEST, ports))

    assert result.command.local is LocalOutcome.COMPLETED
    assert (result.prior, result.current) == (
        authority.current.store,
        authority.candidate.store,
    )
    continuity.assert_called_once_with(
        authority.current, authority.candidate, OLD_TIP, NEW_TIP
    )
    reconcile.assert_called_once_with(
        authority.current,
        authority.candidate,
        authority.document.return_value,
        authority.policy.return_value,
    )
    authority.persist.assert_called_once_with(
        authority.candidate, NEW_CODE, replace_existing=True
    )


@pytest.mark.parametrize(
    "mode",
    [
        "active",
        "ordinary-proposal",
        "different-proposal",
        "retry",
        "same-branch",
        "new-proposal",
    ],
)
def test_bootstrap_replacement_respects_existing_authority(
    authority, monkeypatch, mode
):
    saved = SimpleNamespace(
        anchor=anchor("replacement", "planning-origin"), replacement=object()
    )
    journal = None
    if mode in {"ordinary-proposal", "different-proposal", "retry"}:
        journal = saved
    if mode == "ordinary-proposal":
        journal.replacement = None
    elif mode == "different-proposal":
        journal.anchor = anchor("other")
    elif mode == "new-proposal":
        authority.candidate.store = anchor("planning", "planning-origin")
    monkeypatch.setattr(adoption, "state_directory", Mock(return_value=Path("/state")))
    monkeypatch.setattr(Path, "exists", Mock(return_value=mode == "active"))
    monkeypatch.setattr(adoption, "read_proposal", Mock(return_value=journal))
    prepare = Mock(return_value=SimpleNamespace(operation_id="replacement-op"))
    resume = Mock()
    monkeypatch.setattr(adoption, "prepare_init", prepare)
    monkeypatch.setattr(adoption, "resume_init", resume)

    message = {
        "active": "requires continuity-based reconfiguration",
        "ordinary-proposal": "already holds installation authority",
        "different-proposal": "already holds installation authority",
        "same-branch": "requires a different planning branch",
    }.get(mode)
    if message:
        with pytest.raises(ValueError, match=message):
            adoption.prepare_replacement(REQUEST, "replacement")
        prepare.assert_not_called()
    else:
        assert (
            adoption.prepare_replacement(REQUEST, "replacement") is resume.return_value
        )
        (request,) = prepare.call_args.args
        assert request.planning_branch == "replacement"
        assert request.planning_remote == "planning-origin"
        basis = prepare.call_args.kwargs["replacement"]
        if mode == "retry":
            assert basis is saved.replacement
        else:
            assert basis.anchor == authority.candidate.store
            assert basis.revision == NEW_CODE
        resume.assert_called_once_with(request, "replacement-op")
    if mode in {"same-branch", "new-proposal"}:
        authority.clean.assert_called_once_with(authority.repo, authority.fetch)


@pytest.mark.parametrize(
    "change",
    [
        "required",
        "provider",
        "repository",
        "branch",
        "remote",
        "store",
        "unrelated",
        "failed-removal",
    ],
)
def test_reconfiguration_reconciles_prior_choice_before_recording(
    authority, change, monkeypatch
):
    from aitm_core.setup import protection
    from tests.unit.test_planning_risk import TARGET, observed

    candidate = authority.candidate
    candidate.planning_repository = TARGET.repository
    candidate.store = anchor("planning", "origin")
    candidate.repository.ref = TARGET.ref.name
    authority.transport.return_value = SimpleNamespace(
        observation=SimpleNamespace(observed_commit=NEW_TIP)
    )
    config = SimpleNamespace(
        enforcement=SimpleNamespace(planning_protection="allow_acknowledgement"),
        providers=SimpleNamespace(githost="other"),
    )
    authority.policy.return_value.config = config
    host = SimpleNamespace(inspect_protection=lambda *_: observed(tip=NEW_TIP))
    assert not protection.assess(
        candidate, host, provider="other", confirm=lambda *_: True
    )[1]
    record = protection.path(candidate)
    original = record.read_bytes()
    prior = candidate.store
    if change in ("required", "failed-removal"):
        config.enforcement.planning_protection = "required"
    elif change == "provider":
        config.providers.githost = "different"
    elif change == "repository":
        candidate.planning_repository = "owner/other"
    elif change == "branch":
        candidate.store = anchor("replacement", "origin")
        candidate.repository.ref = candidate.store.planning_ref
    elif change == "remote":
        candidate.store = anchor("planning", "alternate")
    elif change == "store":
        candidate.store = prior.model_copy(update={"store_uuid": "other"})
    else:
        config.limits = SimpleNamespace(idle_gap_minutes=20)
    proposal = adoption.AdoptionProposal(REQUEST)
    if change == "failed-removal":
        monkeypatch.setattr(
            protection, "revoke", Mock(side_effect=OSError("read-only"))
        )
        with pytest.raises(OSError, match="read-only"):
            adoption.reconfigure(proposal)
        authority.persist.assert_not_called()
        return
    assert adoption.reconfigure(proposal).command.local is LocalOutcome.COMPLETED
    candidate.store = prior
    candidate.repository.ref = TARGET.ref.name
    candidate.planning_repository = TARGET.repository
    config.providers.githost = "other"
    config.enforcement.planning_protection = "allow_acknowledgement"
    assert adoption.reconfigure(proposal).command.local is LocalOutcome.COMPLETED
    assert protection.assess(candidate, host, provider="other")[1] == (
        change != "unrelated"
    )
    if change == "unrelated":
        assert record.read_bytes() == original
    else:
        assert not record.exists()
