"""Qualify installed binding source and exact handoff with injected workspace ports."""

from contextlib import nullcontext
from dataclasses import replace
from json import dumps
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import EntityRef, StoryRef
from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.models.operations import story_event_path
from aitm_core.store import binding_history, workspace
from aitm_core.store.backend import Snapshot


@pytest.fixture
def bound_workspace(monkeypatch):
    anchor = StoreAnchor(
        store_uuid="fixture",
        root_commit="1" * 40,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote=None,
    )
    source = SourceSnapshot(commit="2" * 40, tree="3" * 40)
    tip = Snapshot(anchor.planning_ref, "4" * 40, "5" * 40)
    refs = {anchor.code_default_ref: "6" * 40, "refs/heads/work": source.commit}
    repo = SimpleNamespace(
        ref=anchor.planning_ref,
        validate_ref_name=lambda _: None,
        read_tree=lambda revision: (
            tip if revision == tip.revision else SimpleNamespace(tree=source.tree)
        ),
        _run=lambda *args: SimpleNamespace(returncode=0),
        is_commit=lambda _: True,
        worktree_coordinates=lambda: ("/fixture/worktree", "/fixture/common"),
    )
    install = SimpleNamespace(repository=repo, store=anchor, validated_code_ref=None)
    monkeypatch.setattr(workspace, "state_directory", lambda _: Path("/fixture/clone"))
    monkeypatch.setattr(workspace, "_direct_ref", lambda _, name: refs.get(name))
    monkeypatch.setattr(workspace, "_worktrees", lambda *_: ())
    monkeypatch.setattr(
        workspace,
        "_is_ancestor",
        lambda _, earlier, later: earlier != anchor.root_commit,
    )
    owner = workspace.Workspace(install, filesystem=SimpleNamespace())
    request = workspace.BindRequest(
        install,
        StoryRef(story=16),
        BindingPurpose.IMPLEMENTATION,
        "session",
        attempt="attempt",
        branch="refs/heads/work",
        source=source,
    )
    return owner, request, tip, refs


@pytest.mark.parametrize(
    ("case", "error", "message"),
    [
        (
            "unqualified evidence",
            workspace.AuthorityUnavailable,
            "requires existing recovery authority",
        ),
        ("misplaced authority", ValueError, "applies only to the evidence purpose"),
        ("planning selects branch", ValueError, "Only implementation can select"),
        ("attempt absent", ValueError, "requires a story, attempt"),
        ("branch shortened", ValueError, "fully qualified local branch"),
        ("other worktree", workspace.BindingConflict, "belongs to another worktree"),
        (
            "refactor without previous",
            workspace.BindingConflict,
            "must retain the recorded",
        ),
        ("scrap without previous", workspace.BindingConflict, "fresh attempt"),
        (
            "create over previous",
            workspace.BindingConflict,
            "Use explicit scrap or refactor",
        ),
        (
            "branch claimed by another operation",
            workspace.BindingConflict,
            "belongs to another operation",
        ),
        (
            "new branch outside admitted head",
            workspace.BindingConflict,
            "baseline is outside admitted",
        ),
        (
            "existing branch moved",
            workspace.BindingConflict,
            "differs from the pinned head",
        ),
        ("source isn't commit", ValueError, "requires a commit object"),
        (
            "source tree changed",
            workspace.BindingConflict,
            "tree differs from the pinned source",
        ),
    ],
)
def test_workspace_requires_exact_source_and_attributable_branch(
    bound_workspace, case, error, message, monkeypatch
):
    owner, request, _, refs = bound_workspace
    prior = None
    if case == "unqualified evidence":
        request = replace(request, purpose=BindingPurpose.EVIDENCE)
    elif case == "misplaced authority":
        request = replace(
            request, authority=workspace.AuthorityRef("recovery", lambda _: None)
        )
    elif case == "planning selects branch":
        request = replace(request, purpose=BindingPurpose.PLANNING)
    elif case == "attempt absent":
        request = replace(request, attempt=None)
    elif case == "branch shortened":
        request = replace(request, branch="work")
    elif case == "other worktree":
        monkeypatch.setattr(workspace, "_worktrees", lambda *_: ("/fixture/other",))
        monkeypatch.setattr(Path, "resolve", lambda self: self)
    elif case == "refactor without previous":
        request = replace(request, branch_mode="refactor")
    elif case == "scrap without previous":
        request = replace(request, branch_mode="scrap")
    elif case == "create over previous":
        request = replace(request, branch_mode="create")
        prior = SimpleNamespace(branch="refs/heads/old")
    elif case == "branch claimed by another operation":
        request = replace(request, branch_mode="create")
    elif case == "new branch outside admitted head":
        request = replace(request, branch_mode="create")
        refs.pop(request.branch)
        monkeypatch.setattr(workspace, "_is_ancestor", lambda *_: False)
    elif case == "existing branch moved":
        refs[request.branch] = "7" * 40
    elif case == "source isn't commit":
        owner.repo.is_commit = lambda _: False
    else:
        owner.repo.read_tree = lambda _: SimpleNamespace(tree="7" * 40)
    with pytest.raises(error, match=message):
        owner._source(request, prior, "/fixture/worktree")


@pytest.mark.parametrize(
    ("case", "error", "message"),
    [
        (
            "unqualified policy",
            workspace.BindingConflict,
            "installed policy is not current",
        ),
        (
            "missing planning tip",
            workspace.BindingConflict,
            "Planning history is unavailable",
        ),
        (
            "invalid planning history",
            workspace.BindingConflict,
            "history cannot authorize",
        ),
        ("missing scope", workspace.BindingConflict, "scope is absent"),
        ("different entity", workspace.BindingConflict, "different entity identity"),
        ("duplicate path", ValueError, "duplicate or a path outside"),
    ],
)
def test_workspace_reads_only_authorized_pinned_planning_scope(
    bound_workspace, case, error, message, monkeypatch
):
    owner, request, tip, _ = bound_workspace
    rev = None if case == "missing planning tip" else tip.revision
    observation = SimpleNamespace(
        outcome=LocalOutcome.UNAVAILABLE
        if case == "unqualified policy"
        else LocalOutcome.COMPLETED,
        reason=None,
        views=SimpleNamespace(planning=SimpleNamespace(observed_commit=rev)),
    )
    monkeypatch.setattr(
        workspace, "preflight_policy", lambda *_args, cached: observation
    )

    def validate(anchor, revision, *, repository):
        assert (anchor.code_default_ref, revision, repository) == (
            "refs/heads/validated",
            tip.revision,
            owner.repo,
        )
        return SimpleNamespace(
            outcome=LocalOutcome.REFUSED
            if case == "invalid planning history"
            else LocalOutcome.COMPLETED,
            reason=None,
        )

    monkeypatch.setattr(workspace, "validate_history", validate)
    owner.installation.validated_code_ref = "refs/heads/validated"
    event_path = story_event_path(request.scope.story)
    if case == "different entity":
        doc = ".aitm/drafts/2026-12/fixture/draft.md"
        request = replace(
            request, scope=EntityRef(kind="entity", identity="e" * 64, document=doc)
        )
        event_path = doc
        monkeypatch.setattr(workspace, "entity_matches", lambda *_: False)
    elif case == "duplicate path":
        path = ".aitm/stories/000/16/design/current.md"
        request = replace(request, paths=(path, path))
    owner.repo.tree_path_names = lambda _: (
        () if case == "missing scope" else (event_path,)
    )
    owner.repo.read_blobs = lambda _, paths: dict.fromkeys(paths, b"document")
    with pytest.raises(error, match=message):
        owner._plan(request, None)


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("different identity", "different implementation handoff"),
        ("different custody", "different custody"),
        (
            "completed holder changed",
            "recovered implementation lease is no longer current",
        ),
        ("matching pending request", None),
    ],
)
def test_implementation_retry_reuses_only_a_current_matching_lease(
    bound_workspace, case, reason, monkeypatch
):
    owner, request, _, _ = bound_workspace
    binding = object()
    claim = SimpleNamespace(
        operation=SimpleNamespace(
            operation_id="different" if case == "different identity" else "exact"
        ),
        prior=object(),
        binding=binding,
        export="/fixture/export",
    )
    monkeypatch.setattr(
        binding_history,
        "ImplementationClaim",
        SimpleNamespace(model_validate_json=lambda _: claim),
    )
    monkeypatch.setattr(binding_history, "claim_identity", lambda *_: "exact")
    monkeypatch.setattr(binding_history, "complete_claim", lambda *_: binding)
    owner._read_binding_bytes = lambda path: (
        None
        if case == "completed holder changed" and path.endswith("pending.json")
        else b"claim"
    )
    owner._lookup = lambda _: (
        object()
        if case in {"different custody", "completed holder changed"}
        else claim.prior
    )
    finalized = []
    owner.filesystem.finish_claim = lambda *args: finalized.append(args)
    if reason is None:
        assert owner._retry_implementation(request, None) == (
            binding,
            Path("/fixture/export"),
        )
        assert len(finalized) == 1 and finalized[0][-2:] == ("exact.json", b"claim")
    else:
        prior = ("holder", 1) if case == "completed holder changed" else None
        with pytest.raises(workspace.BindingConflict, match=reason):
            owner._retry_implementation(request, prior)
        assert not finalized


def test_workspace_rejects_foreign_binding_observation_before_materializing(
    bound_workspace,
):
    owner, request, _, _ = bound_workspace
    root, git_dir = owner._coordinates()
    receipt = SimpleNamespace(
        scope=request.scope,
        identity="expected",
        worktree=root,
        git_directory=git_dir,
        generation=2,
        model_dump=lambda *, mode, exclude: {},
    )
    owner.filesystem.read = lambda *_: dumps(
        {
            "schema": "aitm.binding-observation/v1",
            "binding": "unexpected",
            "worktree": root,
            "git_directory": git_dir,
            "generation": 1,
        }
    ).encode()
    owner.filesystem.materialize = lambda *_, **__: pytest.fail(
        "foreign observation was overwritten"
    )
    with pytest.raises(
        workspace.BindingConflict, match="Unrecognized binding observation"
    ):
        owner._observe(receipt)


def test_binding_recovers_exact_already_staged_implementation_without_reissuing(
    bound_workspace,
):
    owner, request, _, _ = bound_workspace
    prior = object()
    owner.lock = nullcontext
    owner._retry_implementation = lambda *_: (prior, None)
    assert owner.bind(request) is prior
