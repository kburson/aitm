"""Supply seeded Core verification workflow authority without installed Git."""

import os
from functools import partial
from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core import services
from aitm_core.cli import doctor as doctor_cli
from aitm_core.cli import test as test_cli
from aitm_core.cli import test_prepare
from aitm_core.config import CONFIG_PATH, resolve_policy
from aitm_core.execution import admission
from aitm_core.models.common import LocalOutcome, RefObservation, RefreshResult
from aitm_core.models.operations import story_event_path
from aitm_core.setup import doctor, init
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification import run
from tests.support.c07 import WORKFLOW, WORKFLOW_BYTES, settings_at
from tests.unit.test_c32 import execution_boundary as execution_boundary


@pytest.fixture
def captured_authority(execution_boundary, tmp_path, monkeypatch):
    service, request = execution_boundary
    anchor = service.installation
    repo = anchor.repository
    root = tmp_path / "worktree"
    root.mkdir()
    repo.root = root
    default = anchor.store.code_default_ref
    source_base = request.candidate.source.commit
    blobs = {}
    store_git = repo._git
    require_binding = Workspace.require
    planning = repo.tip()

    def install_tree(ref, commit, files):
        tree = sha256(
            b"".join(
                name.encode() + b"\0" + sha256(raw).digest()
                for name, raw in sorted(files.items())
            )
        ).hexdigest()[:40]
        assert commit not in repo.code_trees
        repo.code_trees[commit] = tree
        blobs[tree] = dict(files)
        repo.refs.refs[ref] = commit
        return {"commit": commit, "tree": tree}

    def read_blobs(tree, paths):
        files = (
            {story_event_path(request.story): repo.log}
            if tree == repo.tip().tree
            else blobs[tree]
        )
        return {path: files[path] for path in paths}

    def tree_entry(path, raw):
        return (
            b"100644 blob "
            + sha256(raw).hexdigest()[:40].encode()
            + b"\t"
            + path.encode()
            + b"\0"
        )

    def git(*args):
        if args == ("worktree", "list", "--porcelain", "-z"):
            return (
                b"worktree "
                + os.fsencode(root)
                + b"\0branch "
                + repo.branch.encode()
                + b"\0\0"
            )
        if args == ("ls-files", "-v", "-z"):
            tree = repo.code_trees[repo.refs.refs[repo.branch]]
            return b"".join(b"H " + path.encode() + b"\0" for path in blobs[tree])
        if args[:3] == ("ls-tree", "-r", "-z"):
            _, _, _, tree = args
            assert tree == repo.code_trees[repo.refs.refs[repo.branch]]
            return b"".join(tree_entry(path, raw) for path, raw in blobs[tree].items())
        if args[:3] == ("--literal-pathspecs", "ls-tree", "-z"):
            _, _, _, tree, separator, path = args
            assert (
                tree == repo.code_trees[repo.refs.refs[default]] and separator == "--"
            )
            if path in ("aitm.user.toml", "aitm.default.toml"):
                return b""
            assert path in {CONFIG_PATH, WORKFLOW}
            return tree_entry(path, blobs[tree][path])
        if args == ("show-ref", "--verify", "--hash", default):
            return repo.refs.refs[default].encode() + b"\n"
        if args == ("cat-file", "-t", repo.refs.refs[default]):
            return b"commit\n"
        if args == ("check-ref-format", repo.ref):
            return b""
        if args == ("rev-parse", "--path-format=absolute", "--git-path", "hooks"):
            return os.fsencode(tmp_path / "hooks") + b"\n"
        return store_git(*args)

    def git_status(command, *args):
        match (command, *args):
            case ("symbolic-ref", "-q", "HEAD"):
                return SimpleNamespace(
                    returncode=0, stdout=repo.branch.encode() + b"\n"
                )
            case ("symbolic-ref", "-q", ref):
                assert ref in {default, repo.branch}
                return SimpleNamespace(returncode=1)
            case ("rev-parse", "--verify", "--quiet", ref):
                assert ref in {default, repo.branch}
                return SimpleNamespace(
                    returncode=0, stdout=repo.refs.refs[ref].encode() + b"\n"
                )
            case ("merge-base", "--is-ancestor", old, new):
                assert (old, new) in {
                    (source_base, repo.refs.refs[repo.branch]),
                    (repo.refs.refs[default], repo.refs.refs[default]),
                }
            case (
                "--no-optional-locks",
                "diff",
                "--quiet",
                "--no-ext-diff",
                "--ignore-submodules=none",
                commit,
                "--",
            ):
                assert commit == repo.refs.refs[repo.branch]
            case _:
                raise AssertionError((command, *args))
        return SimpleNamespace(returncode=0)

    def repository(path, ref):
        assert path == root
        assert ref in {
            repo.ref,
            "refs/heads/aitm-test-probe",
            "refs/heads/aitm-prepare-probe",
            "refs/heads/aitm-doctor-probe",
        }
        return repo

    def require(workspace, *coordinates):
        return require_binding(workspace, *coordinates).model_copy(
            update={
                "worktree": str(root),
                "planning": {"commit": planning.revision, "tree": planning.tree},
            }
        )

    def preflight(installation, *, ports=None, cached=False):
        assert installation == anchor
        result = repo.preflight(installation, ports=ports)
        result.evidence = ()
        result.policy = resolve_policy(
            installation,
            RefreshResult(
                local=RefObservation(
                    ref=default, observed_commit=repo.refs.refs[default]
                )
            ),
        )
        return result

    def history(store, revision, *, repository):
        assert (
            store == anchor.store
            and repository is repo
            and revision == repo.tip().revision
        )
        return SimpleNamespace(outcome=LocalOutcome.COMPLETED, reason=None)

    monkeypatch.setattr(repo, "_git", git)
    for method in (
        Repository.read_worktree_records,
        Repository.read_index_status_records,
        Repository.read_tree_entries,
        Repository.read_cached_and_untracked_names,
    ):
        monkeypatch.setattr(repo, method.__name__, method.__get__(repo), raising=False)
    monkeypatch.setattr(repo, "_run", git_status)
    monkeypatch.setattr(repo, "read_blobs", read_blobs, raising=False)
    monkeypatch.setattr(repo, "oid_length", 40, raising=False)
    for name in (
        "validate_ref_name",
        "read_exact_ref",
        "require_direct_ref",
        "is_commit",
        "is_ancestor",
        "has_tree_entry",
        "has_regular_blob",
    ):
        monkeypatch.setattr(
            repo, name, getattr(Repository, name).__get__(repo), raising=False
        )
    monkeypatch.setattr(Workspace, "require", require)
    for module in (doctor_cli, init, test_cli, test_prepare):
        monkeypatch.setattr(module, "Repository", repository)
    for module in (admission, doctor, run, test_prepare):
        monkeypatch.setattr(module, "preflight_policy", preflight)
    monkeypatch.setattr(doctor, "validate_history", history)
    monkeypatch.setattr(
        services,
        "bound_attempt_check",
        lambda context, _: service.ports.attempt_preflight(context),
    )
    monkeypatch.chdir(root)

    settings = (
        settings_at(anchor.store.root_commit)
        .replace("uv run pytest", "uv run python verify.py")
        .replace('githost = "none"', 'githost = "github"')
    )
    allow = settings.replace('prepare_network = "deny"', 'prepare_network = "allow"')

    def policy(commit, content):
        install_tree(
            default,
            commit,
            {
                CONFIG_PATH: content.encode(),
                WORKFLOW: WORKFLOW_BYTES,
                ".gitignore": b"/.aitm/\n",
            },
        )
        return preflight(anchor, cached=True).policy

    committed = policy("1" * 40, allow)
    init._record_installation(anchor, committed.revision)
    assert init._active_installation(repo) == (anchor, committed.revision)
    assert (
        committed.config.test.prepare_network == "allow" and not committed.writes_fenced
    )
    monkeypatch.setattr(
        test_cli, "handle", partial(test_cli.handle, ports=services.ServicePorts())
    )
    return root, repo, request, install_tree, settings, policy
