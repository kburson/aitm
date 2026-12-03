"""Verify capture sequencing without a live worktree or repository."""

from contextlib import contextmanager
from dataclasses import replace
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
from tests.support.bundle_filesystem import MemoryBundleFilesystem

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
    explicit_root = tmp_path / "explicit-exports"
    filesystem = MemoryBundleFilesystem(root)
    filesystem.mkdir(explicit_root)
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
    stage = Mock(wraps=filesystem.create_capture)
    filesystem.create_capture = stage
    for name, value in {
        "_outside_worktrees": outside,
        "Workspace": Workspace,
        "_source": source,
        "_tracked": tracked,
        "_extra_paths": extra_paths,
        "_read_extra": extra,
        "BUNDLE_FILESYSTEM": filesystem,
        "_discard": discard,
    }.items():
        monkeypatch.setattr(unit, name, value)

    return SimpleNamespace(
        root=root,
        explicit_root=explicit_root,
        worktree=worktree,
        binding=binding,
        policy=policy,
        state=state,
        filesystem=filesystem,
        lock=Workspace(installation).lock,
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
    filesystem = case.filesystem
    assert result.directory.parent == expected_parent
    assert S_IMODE(filesystem.directories[result.directory].mode) == 0o700
    for root, path, data, mode in (
        (result.directory, "manifest.json", expected.content, 0o444),
        (result.source_directory, _TRACKED, _TRACKED_BYTES, 0o555),
        (result.source_directory, _EXTRA, _EXTRA_BYTES, 0o444),
    ):
        file = filesystem.files[root / path]
        assert file.data == data and S_IMODE(file.info.mode) == mode
    assert all(
        S_IMODE(filesystem.directories[path].mode) == 0o555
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


def test_capture_reads_pinned_blobs_even_when_export_ignore_is_declared(
    export_boundary, monkeypatch
):
    case = export_boundary
    tracked = {
        ".gitattributes": f"{_TRACKED} export-ignore\n".encode(),
        _TRACKED: b"exact\x00\n",
    }
    monkeypatch.setattr(
        unit, "_tracked", lambda *_: {".gitattributes": False, _TRACKED: True}
    )

    def read_blobs(tree, paths):
        assert case.state.held and tree == _CURRENT.tree
        assert paths == tuple(tracked)
        return tracked

    case.installation.repository.read_blobs = read_blobs
    result = case.capture()
    assert {
        path: case.filesystem.files[result.source_directory / path].data
        for path in tracked
    } == tracked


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
    with case.filesystem.open(case.root) as directory:
        assert not directory.names()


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

    case.stage.assert_called_once_with(case.root)
    assert case.discard.call_count == 1
    (attempted,) = case.discard.call_args.args
    assert attempted.parent == case.root
    assert attempted not in case.filesystem.directories
    with case.filesystem.open(case.root) as directory:
        assert not directory.names()


@pytest.mark.parametrize(
    "tamper",
    ("directory", "hardlink", "forged-manifest", "changed-extra", "changed-source"),
)
def test_capture_refuses_tampered_bundle_or_drifted_inputs_on_fake_filesystem(
    export_boundary, tamper
):
    case = export_boundary
    filesystem = case.filesystem
    exported = case.capture()
    root = exported.source_directory

    def applicable():
        with case.lock():
            return unit.capture_applicable(
                case.installation, case.binding, case.policy, exported
            )

    assert applicable()
    if tamper == "directory":
        filesystem.mkdir(root / "unexpected", 0o555)
    elif tamper == "hardlink":
        path = root / _TRACKED
        entry = filesystem.files[path]
        filesystem.files[path] = replace(entry, info=replace(entry.info, links=2))
    elif tamper == "forged-manifest":
        forged = exported.manifest.model_copy(
            update={"entries": exported.manifest.entries[:1]}
        )
        filesystem.discard(root / "src")
        receipt = exported.directory / "manifest.json"
        filesystem.files[receipt] = replace(
            filesystem.files[receipt], data=forged.content
        )
        exported = replace(exported, manifest=forged)
    elif tamper == "changed-extra":
        case.state.data = b"mutated original input"
    else:
        case.state.source = _PRIOR
    assert applicable() is False
