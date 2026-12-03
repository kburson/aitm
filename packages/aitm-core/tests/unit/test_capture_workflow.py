"""Verify capture sequencing without a live worktree or repository."""

from contextlib import contextmanager
from hashlib import sha256
from stat import S_IMODE
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.config import CommittedFile
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.models.verification import CapturedInput, CaptureManifest
from aitm_core.verification import capture as unit

_ANCHOR = StoreAnchor(
    store_uuid="fixture-planning",
    code_default_ref="refs/heads/trunk",
    planning_ref="refs/heads/planning",
    planning_remote=None,
    root_commit="0" * 40,
)
_PRIOR = SourceSnapshot(commit="a" * 40, tree="b" * 40)
_CURRENT = SourceSnapshot(commit="c" * 40, tree="d" * 40)
_POLICY = SourceSnapshot(commit="e" * 40, tree="f" * 40)
_TRACKED = "src/tool.py"
_EXTRA = "fixtures/report.json"
_TRACKED_BYTES = b"tracked source fixture\n"
_EXTRA_BYTES = b'{"input":true}\n'
_POLICY_DATA = b"committed policy fixture"
_INPUTS = ("fixtures/*.json", "src/*.py")


@pytest.fixture
def export_boundary(tmp_path, monkeypatch):
    root = tmp_path / "exports"
    root.mkdir()
    explicit_root = tmp_path / "explicit-exports"
    explicit_root.mkdir()
    worktree = tmp_path / "observed-worktree"
    binding = Binding(
        identity="fixture-binding",
        generation=4,
        anchor=_ANCHOR,
        scope=StoryRef(story=640),
        purpose=BindingPurpose.IMPLEMENTATION,
        session="fixture-session",
        worktree=str(worktree),
        git_directory="/fixture/git",
        planning=_POLICY,
        paths=(),
        attempt="fixture-attempt",
        branch="refs/heads/fixture",
        source=_PRIOR,
    )
    policy = SimpleNamespace(
        revision=_POLICY.commit,
        tree=_POLICY.tree,
        source=CommittedFile(".aitm.toml", _POLICY_DATA),
        config=SimpleNamespace(test=SimpleNamespace(inputs=_INPUTS)),
    )
    state = SimpleNamespace(
        held=False, source=_CURRENT, extras={_EXTRA, _TRACKED}, data=_EXTRA_BYTES
    )
    events = []

    def read_blobs(tree, paths):
        assert state.held and (tree, paths) == (_CURRENT.tree, (_TRACKED,))
        events.append(("read-tree", tree))
        return {_TRACKED: _TRACKED_BYTES}

    installation = SimpleNamespace(
        store=_ANCHOR,
        repository=SimpleNamespace(read_blobs=read_blobs),
    )

    class Workspace:
        def __init__(self, owner):
            assert owner is installation

        @contextmanager
        def lock(self):
            assert not state.held
            state.held = True
            try:
                yield
            finally:
                state.held = False

    def source(owner, observed_binding, observed_policy):
        assert state.held
        assert (owner, observed_binding, observed_policy) == (
            installation,
            binding,
            policy,
        )
        events.append(("source", state.source))
        return state.source

    def tracked(owner, observed_source):
        assert owner is installation and observed_source == _CURRENT and state.held
        return {_TRACKED: True}

    def extra_paths(owner, declarations):
        assert state.held and owner is installation and declarations == _INPUTS
        return set(state.extras)

    def read_extra(path, name):
        assert state.held and (path, name) == (worktree, _EXTRA)
        events.append(("read-extra", state.data))
        return state.data, False

    outside = Mock()
    extra = Mock(side_effect=read_extra)
    discard = Mock(wraps=unit._discard)
    stage = Mock(wraps=unit.mkdtemp)
    real_discard = unit._discard
    for name, value in {
        "_outside_worktrees": outside,
        "Workspace": Workspace,
        "_source": source,
        "_tracked": tracked,
        "_extra_paths": extra_paths,
        "_read_extra": extra,
        "gettempdir": lambda: str(root),
        "_discard": discard,
        "mkdtemp": stage,
    }.items():
        monkeypatch.setattr(unit, name, value)

    try:
        yield SimpleNamespace(
            root=root,
            explicit_root=explicit_root,
            worktree=worktree,
            binding=binding,
            policy=policy,
            state=state,
            events=events,
            outside=outside,
            extra=extra,
            observe_extra=read_extra,
            discard=discard,
            stage=stage,
            installation=installation,
            capture=lambda **kwargs: unit.capture_inputs(
                installation, binding, policy, **kwargs
            ),
        )
    finally:
        for parent in (root, explicit_root):
            for export in parent.iterdir():
                real_discard(export)


@pytest.mark.parametrize("parent", ["default", "explicit"])
def test_capture_exports_exact_sorted_private_bytes_and_manifest(
    export_boundary, parent
):
    case = export_boundary
    expected = CaptureManifest(
        authority_store="fixture-planning",
        story=640,
        attempt="fixture-attempt",
        binding="fixture-binding",
        generation=4,
        branch="refs/heads/fixture",
        source=_CURRENT,
        policy=_POLICY,
        policy_digest=sha256(_POLICY_DATA).hexdigest(),
        declarations=_INPUTS,
        output_roots=("build", "out"),
        entries=(
            CapturedInput(
                path=_EXTRA,
                origin="extra",
                digest=sha256(_EXTRA_BYTES).hexdigest(),
                executable=False,
            ),
            CapturedInput(
                path=_TRACKED,
                origin="tracked",
                digest=sha256(_TRACKED_BYTES).hexdigest(),
                executable=True,
            ),
        ),
    )

    requested = case.explicit_root if parent == "explicit" else None
    expected_parent = requested if requested is not None else case.root
    result = case.capture(
        parent=requested,
        output_roots=("out", "build", "out"),
    )

    assert result.manifest == expected
    assert (
        result.directory.parent == expected_parent
        and S_IMODE(result.directory.stat().st_mode) == 0o700
    )
    assert (result.directory / "manifest.json").read_bytes() == expected.content
    assert S_IMODE((result.directory / "manifest.json").stat().st_mode) == 0o444
    assert (result.source_directory / _TRACKED).read_bytes() == _TRACKED_BYTES
    assert S_IMODE((result.source_directory / _TRACKED).stat().st_mode) == 0o555
    assert (result.source_directory / _EXTRA).read_bytes() == _EXTRA_BYTES
    assert S_IMODE((result.source_directory / _EXTRA).stat().st_mode) == 0o444
    assert all(
        S_IMODE(path.stat().st_mode) == 0o555
        for path in (
            result.source_directory,
            result.source_directory / "src",
            result.source_directory / "fixtures",
        )
    )
    first, *reads, last = case.events
    assert first == last == ("source", _CURRENT)
    assert reads.count(("read-tree", _CURRENT.tree)) == 1
    assert reads.count(("read-extra", _EXTRA_BYTES)) == 2
    assert len(reads) == 3
    case.outside.assert_called_once_with(case.installation, expected_parent)
    case.discard.assert_not_called()


@pytest.mark.parametrize(
    ("root", "refused"),
    [
        (_TRACKED, True),
        ("src", True),
        (_TRACKED + "/nested", True),
        ("src2/tool.py", False),
        ("src/tool.pyc", False),
    ],
    ids=[
        "same",
        "contains-input",
        "inside-input",
        "different-directory",
        "similar-filename",
    ],
)
def test_output_fence_uses_path_boundaries(root, refused):
    if refused:
        with pytest.raises(unit.CaptureUnavailable, match="overlap captured input"):
            unit._check_outputs(_TRACKED, (root,))
    else:
        unit._check_outputs(_TRACKED, (root,))


@pytest.mark.parametrize("fault", ["registered-worktree", "overlap", "missing-parent"])
def test_capture_refuses_unqualified_destination_before_export(export_boundary, fault):
    case = export_boundary
    if fault == "registered-worktree":
        case.outside.side_effect = unit.CaptureUnavailable("registered worktree")
    outputs = ("fixtures",) if fault == "overlap" else ()
    parent = case.root / "missing" if fault == "missing-parent" else case.root
    expected = {
        "registered-worktree": "registered worktree",
        "overlap": "overlap captured input",
        "missing-parent": "No such file",
    }[fault]

    with pytest.raises(unit.CaptureUnavailable, match=expected):
        case.capture(parent=parent, output_roots=outputs)

    case.stage.assert_not_called()
    case.discard.assert_not_called()
    assert not list(case.root.iterdir())


@pytest.mark.parametrize("change", ["extra-membership", "extra-bytes", "source"])
def test_capture_discards_export_when_input_observations_drift(export_boundary, change):
    case = export_boundary

    def moving_observation(*args):
        read = case.observe_extra(*args)
        if change == "extra-membership":
            case.state.extras.remove(_EXTRA)
        elif change == "extra-bytes":
            case.state.data = b"different input"
        else:
            case.state.source = _PRIOR
        return read

    case.extra.side_effect = moving_observation
    expected = {
        "extra-membership": "input membership changed",
        "extra-bytes": "extra input changed",
        "source": "exact source changed",
    }[change]

    with pytest.raises(unit.CaptureUnavailable, match=expected):
        case.capture()

    case.stage.assert_called_once_with(prefix="aitm-capture-", dir=case.root)
    assert case.discard.call_count == 1
    (attempted,) = case.discard.call_args.args
    assert attempted.parent == case.root
    assert not attempted.exists() and not list(case.root.iterdir())
