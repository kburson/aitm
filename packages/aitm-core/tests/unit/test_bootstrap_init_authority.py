"""Verify bootstrap and adoption use exact retained authority and injected effects."""

from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.services import ServicePorts
from aitm_core.setup import init
from aitm_core.setup.journal import BootstrapProposal, ReplacementBasis
from aitm_core.store.fetch import Freshness
from tests.unit.test_c11_journal import journal as journal

_ROOT = Path("/fixture/worktree")
_STATE = Path("/fixture/common")
_CODE = "refs/heads/trunk"
_PLANNING = "refs/heads/project/records"
_REVISION = "c" * 40


@pytest.fixture
def proposal(journal):
    return BootstrapProposal.model_validate(journal)


@pytest.fixture
def bootstrap_repo(monkeypatch, proposal):
    repo = SimpleNamespace(
        root=_ROOT,
        ref=_PLANNING,
        _oid=lambda value: value,
        validate_ref_name=lambda _: None,
        tip=lambda: SimpleNamespace(revision=proposal.initial_tip),
        read_tree=lambda revision: SimpleNamespace(tree=revision),
        read_blobs=lambda _, paths: dict.fromkeys(paths),
        is_ancestor=lambda *_: True,
    )
    repo.has_tree_entry = lambda tree, path: (
        path == ".aitm.toml" and repo.read_blobs(tree, (path,))[path] is not None
    )
    repo.has_regular_blob = repo.has_tree_entry
    repo._run = lambda *_: SimpleNamespace(stdout=_CODE.encode(), returncode=0)
    refs = {_CODE: _REVISION}
    request = init.InitRequest(_ROOT, "trunk", "project/records")
    mutations = []
    gate = SimpleNamespace(assert_excluded=lambda: mutations.append("exclusive"))
    monkeypatch.setattr(init, "Repository", lambda *_: repo)
    monkeypatch.setattr(init, "_direct_ref", lambda _, name: refs.get(name))
    monkeypatch.setattr(init, "ref_gate", lambda *_: nullcontext(gate))
    monkeypatch.setattr(init, "state_directory", lambda _: _STATE)
    monkeypatch.setattr(init, "read_proposal", lambda _: proposal)
    monkeypatch.setattr(
        init, "record_proposal", lambda _, entry: mutations.append(entry)
    )
    monkeypatch.setattr(init, "_check_history", lambda *_: None)
    monkeypatch.setattr(init, "_is_ancestor", lambda *_: True)
    monkeypatch.setattr(
        init, "_drop_candidate", lambda _, fetched: mutations.append(fetched)
    )
    monkeypatch.setattr(Path, "exists", lambda _: False)
    monkeypatch.setattr(Path, "is_symlink", lambda _: False)
    return repo, request, refs, mutations


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("missing code", "selected default branch does not exist"),
        ("wrong worktree", "default worktree"),
        ("committed config", "Committed installation already exists"),
        ("occupied workflow", "prevents new bootstrap"),
        ("missing hosted evidence", "Could not observe the hosted planning branch"),
        ("existing hosted planning", "hosted planning branch exists"),
        ("different saved refs", "already exists for different refs"),
    ],
)
def test_new_initialization_checks_local_and_hosted_authority_before_allocating(
    bootstrap_repo, proposal, case, reason, monkeypatch
):
    repo, request, refs, changes = bootstrap_repo
    selected = proposal if case == "different saved refs" else None
    monkeypatch.setattr(init, "read_proposal", lambda _: selected)
    monkeypatch.setattr(
        init, "_allocate", lambda *_: pytest.fail("bootstrap allocation was attempted")
    )
    if case == "missing code":
        refs.clear()
    elif case == "wrong worktree":
        repo._run = lambda *_: SimpleNamespace(stdout=b"refs/heads/other", returncode=0)
    elif case == "committed config":
        repo.read_blobs = lambda _, paths: dict.fromkeys(paths, b"already committed")
    elif case == "occupied workflow":
        monkeypatch.setattr(
            Path, "is_symlink", lambda path: path.name == init.WORKFLOW_PATH
        )
    elif case in {
        "missing hosted evidence",
        "existing hosted planning",
        "different saved refs",
    }:
        request = replace(request, planning_remote="origin")
    observed = SimpleNamespace(
        observation=None
        if case == "missing hosted evidence"
        else SimpleNamespace(observed_commit=proposal.initial_tip),
        reason=None,
    )
    monkeypatch.setattr(init, "_fetch", lambda *_: observed)
    with pytest.raises(ValueError, match=reason):
        init.prepare_init(request)
    assert changes == (
        [observed]
        if case in {"missing hosted evidence", "existing hosted planning"}
        else []
    )


def test_bootstrap_needs_both_policy_and_workflow_before_creating_objects(
    bootstrap_repo,
):
    repo, request, _, _ = bootstrap_repo
    with pytest.raises(ValueError, match="requires --review-policy and --workflow"):
        init._allocate(repo, _CODE, request)


@pytest.mark.parametrize("case", ["ancestor changed", "store record changed"])
def test_retained_bootstrap_history_needs_same_anchor_and_identity(
    proposal, case, monkeypatch
):
    monkeypatch.setattr(
        init,
        "validate_history",
        lambda *_, **__: SimpleNamespace(outcome=LocalOutcome.COMPLETED, reason=None),
    )
    repo = SimpleNamespace(
        is_ancestor=lambda *_: case != "ancestor changed",
        read_tree=lambda revision: SimpleNamespace(tree=revision),
        read_blobs=lambda revision, paths: dict.fromkeys(paths, revision.encode()),
    )
    with pytest.raises(ValueError, match="history differs|identity differs"):
        init._check_history(repo, proposal, _REVISION)


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("local default missing", "anchored code default is unavailable"),
        ("hosted default missing", "hosted code default is unavailable"),
        ("divergent default", "do not share a verified history"),
    ],
)
def test_bootstrap_code_candidate_refuses_missing_or_unrelated_history(
    bootstrap_repo, mode, reason, monkeypatch
):
    repo, _, refs, changes = bootstrap_repo
    if mode == "local default missing":
        refs.clear()
    fetch = SimpleNamespace(
        observation=None
        if mode == "hosted default missing"
        else SimpleNamespace(observed_commit="9" * 40),
        ref="refs/aitm/candidates/code",
        reason=None,
    )
    monkeypatch.setattr(init, "_fetch", lambda *_: fetch)
    monkeypatch.setattr(init, "_is_ancestor", lambda *_: False)
    with pytest.raises(ValueError, match=reason):
        init._code_candidate(
            repo, _CODE, None if mode == "local default missing" else "origin"
        )
    assert changes == ([] if mode == "local default missing" else [fetch])


@pytest.mark.parametrize(
    "case", ["missing descriptor anchor", "route differs", "match"]
)
def test_existing_installation_is_never_overwritten_without_exact_authority(
    bootstrap_repo, proposal, case, monkeypatch
):
    repo, _, _, changes = bootstrap_repo
    filesystem = SimpleNamespace(
        read=lambda path: b'{"accepted_revision":"preserved"}',
        exists=lambda _: True,
        ensure_directory=lambda path, *, mode: changes.append((path, mode)),
    )
    monkeypatch.setattr(init, "STATE_FILESYSTEM", filesystem)
    if case == "missing descriptor anchor":
        with pytest.raises(ValueError, match="no retained anchor authority"):
            init._active_installation(repo)
        assert not changes
    else:
        installation = init._installation(repo, proposal)
        active = SimpleNamespace(
            routing=object() if case == "route differs" else installation.routing,
            code_remote=installation.code_remote,
        )
        monkeypatch.setattr(init, "_active_installation", lambda _: (active, _REVISION))
        monkeypatch.setattr(
            init,
            "prepare_file",
            lambda *_: pytest.fail("existing installation rewritten"),
        )
        if case == "route differs":
            with pytest.raises(
                ValueError, match="authority differs from the proposed anchor"
            ):
                init._record_installation(installation, _REVISION)
        else:
            init._record_installation(installation, _REVISION)
        assert changes == [(_STATE, 0o700)]


@pytest.mark.parametrize(
    "case", ["factory failed", "adapter missing", "adapter present"]
)
def test_provider_registration_retains_missing_or_available_ports(case):
    adapters = SimpleNamespace(backlog=object(), host=object())

    def backlog():
        if case == "factory failed":
            raise RuntimeError("provider initialization failed")
        return None if case == "adapter missing" else adapters.backlog

    registry = SimpleNamespace(
        extension_status=lambda _: SimpleNamespace(
            registration=SimpleNamespace(backlog_factory=backlog), reason=None
        ),
        git_host_factory=lambda _: SimpleNamespace(
            registration=lambda: adapters.host, reason=None
        ),
    )
    selected = SimpleNamespace(backlog="extension-backlog", githost="extension-host")
    ports, pending = init._init_provider_ports(ServicePorts(), selected, registry)
    assert ports.init_git_host is adapters.host
    if case == "adapter present":
        assert ports.init_provider is adapters.backlog and pending == {}
    else:
        assert ports.init_provider is None
        reason = (
            "provider initialization failed"
            if case == "factory failed"
            else "no adapter"
        )
        assert reason in pending["init_provider"]


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("original local", "Original planning history is available locally"),
        ("remote unobserved", "Cannot prove the original planning branch is absent"),
        ("remote present", "planning history became available"),
        ("remote absent", None),
        ("none local or hosted", None),
    ],
)
def test_replacement_requires_conclusive_absence_of_original_history(
    bootstrap_repo, proposal, case, reason, monkeypatch
):
    repo, _, refs, changes = bootstrap_repo
    if case == "original local":
        refs[_PLANNING] = proposal.initial_tip
    repo._run = lambda *_: SimpleNamespace(returncode=1)
    original = proposal.anchor.model_copy(
        update={"planning_remote": None if case == "none local or hosted" else "origin"}
    )
    observed = SimpleNamespace(
        observation=None
        if case == "remote unobserved"
        else SimpleNamespace(
            observed_commit=_REVISION if case == "remote present" else None,
        )
    )
    monkeypatch.setattr(init, "_fetch", lambda *_: observed)
    if reason is None:
        assert init._assert_original_missing(repo, original) is None
    else:
        with pytest.raises(ValueError, match=reason):
            init._assert_original_missing(repo, original)
    assert changes == (
        [] if case in {"original local", "none local or hosted"} else [observed]
    )


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("remote unreadable", "Cannot observe the hosted planning ref"),
        ("old branch disappeared", "previously verified planning branch disappeared"),
        ("existing trusted history", None),
        ("create new branch", None),
    ],
)
def test_bootstrap_publication_creates_only_a_proven_absent_never_observed_branch(
    bootstrap_repo, proposal, case, reason, monkeypatch
):
    repo, _, _, changes = bootstrap_repo
    proposal = proposal.model_copy(
        update={
            "anchor": proposal.anchor.model_copy(update={"planning_remote": "origin"})
        }
    )
    installation = SimpleNamespace(repository=repo)
    observed = SimpleNamespace(
        observation=None
        if case == "remote unreadable"
        else SimpleNamespace(
            observed_commit=proposal.initial_tip
            if case == "existing trusted history"
            else None,
        ),
        reason=None,
    )
    monkeypatch.setattr(init, "_fetch", lambda *_: observed)
    monkeypatch.setattr(
        init,
        "refresh",
        lambda _, *, cached: SimpleNamespace(
            shared=SimpleNamespace(
                valid_tip=_REVISION if case == "old branch disappeared" else None,
            )
        ),
    )
    monkeypatch.setattr(
        init,
        "_check_history",
        lambda repo, received, revision: changes.append((received, revision)),
    )
    monkeypatch.setattr(
        init,
        "GitRemoteAdapter",
        lambda _: SimpleNamespace(
            push_with_lease=lambda *args: changes.append(args),
        ),
    )
    result = init._bootstrap_publish(installation, proposal)
    if reason is None:
        assert result is None
    else:
        assert reason in result
    prior = {
        "create new branch": [("origin", proposal.initial_tip, None)],
        "existing trusted history": [(proposal, proposal.initial_tip)],
    }.get(case, [])
    assert changes == [*prior, observed]


def test_bootstrap_does_not_prepare_files_in_an_unrelated_worktree(
    bootstrap_repo, proposal, monkeypatch
):
    repo, _, _, _ = bootstrap_repo
    repo._run = lambda *_: SimpleNamespace(stdout=b"refs/heads/other")
    monkeypatch.setattr(
        init, "prepare_file", lambda *_: pytest.fail("wrong worktree changed")
    )
    assert init._prepare_worktree(repo, proposal) == ()


@pytest.mark.parametrize(
    ("case", "outcome", "reason"),
    [
        ("unknown operation", None, "Unknown bootstrap operation"),
        ("replacement history rewound", None, "Replacement policy must extend"),
        (
            "different committed proposal",
            None,
            "exact bootstrap proposal has not landed",
        ),
        (
            "activated history rewound",
            None,
            "no longer contains the activated bootstrap",
        ),
        ("activated local bootstrap", LocalOutcome.COMPLETED, None),
        (
            "hosted publication pending",
            LocalOutcome.COMPLETED,
            "hosted planning unavailable",
        ),
        (
            "hosted verification pending",
            LocalOutcome.COMPLETED,
            "publication remains pending",
        ),
    ],
)
def test_bootstrap_resume_requires_current_activation_and_verified_publication(
    bootstrap_repo, proposal, case, outcome, reason, monkeypatch
):
    repo, request, _, changes = bootstrap_repo
    if case == "replacement history rewound":
        basis = ReplacementBasis(anchor=proposal.anchor, revision="9" * 40)
        proposal = proposal.model_copy(update={"replacement": basis})
    elif case in {"activated history rewound", "activated local bootstrap"}:
        proposal = proposal.model_copy(update={"activated_revision": "8" * 40})
    elif case.startswith("hosted"):
        proposal = proposal.model_copy(
            update={
                "anchor": proposal.anchor.model_copy(
                    update={"planning_remote": "origin"}
                )
            }
        )
    monkeypatch.setattr(init, "read_proposal", lambda _: proposal)
    monkeypatch.setattr(init, "_assert_original_missing", lambda *_: None)
    monkeypatch.setattr(init, "_is_ancestor", lambda *_: not case.endswith("rewound"))
    fetched = object()
    monkeypatch.setattr(init, "_code_candidate", lambda *_: (_REVISION, _CODE, fetched))
    repo.read_blobs = lambda _, paths: dict.fromkeys(paths, b"committed")
    settled = init.InitResult(
        init.CommandResult(operation_id="bootstrap", local=LocalOutcome.COMPLETED)
    )
    proposed_policy = SimpleNamespace(
        source=SimpleNamespace(
            content=b"foreign"
            if case == "different committed proposal"
            else proposal.config.encode()
        ),
        workflow=SimpleNamespace(content=proposal.workflow.encode()),
    )
    monkeypatch.setattr(init, "_load_policy", lambda *_: proposed_policy)
    monkeypatch.setattr(init, "_ready", lambda *args: settled)
    monkeypatch.setattr(
        init,
        "_bootstrap_publish",
        lambda *_: (
            "hosted planning unavailable"
            if case == "hosted publication pending"
            else None
        ),
    )
    monkeypatch.setattr(
        init,
        "refresh",
        lambda *_, **__: SimpleNamespace(shared=None, code_freshness=Freshness.STALE),
    )
    selected = "unknown" if case == "unknown operation" else proposal.operation_id
    if outcome is None:
        with pytest.raises(ValueError, match=reason):
            init.resume_init(request, selected)
    else:
        observed = init.resume_init(request, selected)
        assert observed.command.local == outcome
        if reason is not None:
            assert reason in observed.command.evidence[0]
            assert observed.command.publication == PublicationOutcome.PENDING
    if case != "unknown operation":
        assert changes[-1] is fetched


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("changed selected default", "cannot change the selected code default"),
        ("lost committed policy", "has lost its committed policy"),
        ("wrong planning remote", "requested remote differs"),
        ("wrong committed trunk", "does not name the selected code default"),
        ("accepted policy rewound", "does not extend the accepted policy"),
        ("adopt retained replacement", None),
        ("third anchor", "differs from both retained proposals"),
        ("missing original planning", "original planning objects are unavailable"),
        ("missing replacement planning", None),
        ("local planning invalid", "Local planning history does not match"),
        ("hosted planning pending", "has not been published or could not be verified"),
        ("hosted replacement pending", None),
    ],
)
def test_adopt_committed_refuses_anchor_rewrites_and_waits_for_authoritative_history(
    bootstrap_repo, proposal, case, reason, monkeypatch
):
    repo, request, refs, changes = bootstrap_repo
    active_cases = {
        "changed selected default",
        "lost committed policy",
        "accepted policy rewound",
    }
    replacement_cases = {
        "adopt retained replacement",
        "third anchor",
        "missing replacement planning",
        "hosted replacement pending",
    }
    hosted = case.startswith("hosted")
    original = proposal.anchor.model_copy(update={"store_uuid": "original-store"})
    if case in replacement_cases:
        proposal = proposal.model_copy(
            update={"replacement": ReplacementBasis(anchor=original, revision="7" * 40)}
        )
    else:
        monkeypatch.setattr(init, "read_proposal", lambda _: None)
    if hosted:
        request = replace(request, code_remote="origin")
    if case == "wrong planning remote":
        request = replace(request, planning_remote="other")
    if case == "local planning invalid":
        refs[_PLANNING] = proposal.initial_tip
    if case in active_cases:
        monkeypatch.setattr(
            Path, "exists", lambda path: path.name == "installation.json"
        )
        active_store = original.model_copy(
            update={
                "code_default_ref": "refs/heads/different"
                if case == "changed selected default"
                else _CODE
            }
        )
        active = SimpleNamespace(
            store=active_store, repository=repo, code_remote=request.code_remote
        )
        monkeypatch.setattr(init, "_active_installation", lambda _: (active, "7" * 40))
    discovered = proposal.anchor if case == "adopt retained replacement" else original
    if case == "third anchor":
        discovered = discovered.model_copy(update={"store_uuid": "foreign-store"})
    installation = SimpleNamespace(repository=repo, store=discovered)
    if case in replacement_cases:
        monkeypatch.setattr(init, "read_proposal", lambda _: proposal)
    monkeypatch.setattr(init, "_from_config", lambda *_: installation)
    fetched = object()
    monkeypatch.setattr(
        init,
        "_code_candidate",
        lambda *_: (_REVISION, _CODE, fetched if hosted else None),
    )
    repo.read_blobs = lambda _, paths: dict.fromkeys(
        paths, None if case == "lost committed policy" else b"committed"
    )
    config = SimpleNamespace(
        store=SimpleNamespace(
            branch=request.planning_branch,
            remote="origin",
            trunk="foreign"
            if case == "wrong committed trunk"
            else f"origin/{request.default_branch}"
            if hosted
            else request.default_branch,
        )
    )
    monkeypatch.setattr(
        init, "CommittedConfig", SimpleNamespace(model_validate=lambda _: config)
    )
    monkeypatch.setattr(
        init,
        "select_config",
        lambda *_: (
            None
            if case == "lost committed policy"
            else SimpleNamespace(content=b"[store]\n")
        ),
    )
    monkeypatch.setattr(
        init, "_is_ancestor", lambda *_: case != "accepted policy rewound"
    )
    monkeypatch.setattr(init, "_load_policy", lambda *_: object())
    monkeypatch.setattr(
        init,
        "validate_history",
        lambda *_, **__: SimpleNamespace(outcome=LocalOutcome.INTEGRITY_ERROR),
    )
    monkeypatch.setattr(
        init,
        "refresh",
        lambda *_: SimpleNamespace(shared=None, code_freshness=Freshness.UNKNOWN),
    )
    monkeypatch.setattr(
        init, "_ready", lambda *_: pytest.fail("unqualified bootstrap was installed")
    )
    if reason is None:
        assert init.adopt_committed(request) is None
    elif case in {"missing original planning", "hosted planning pending"}:
        result = init.adopt_committed(request)
        assert result.command.local == LocalOutcome.COMPLETED
        assert reason in result.command.evidence[0]
        assert result.command.pending == ("bootstrap-history",)
    else:
        with pytest.raises(ValueError, match=reason):
            init.adopt_committed(request)
    assert changes == ([fetched] if hosted else [])
