"""Check the object adapter's parsing and failure decisions without invoking Git."""

import os
from contextlib import nullcontext
from pathlib import Path
from subprocess import CompletedProcess

import pytest

from aitm_core.store import objects
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree
from tests.support.c05 import REF

ROOT = Path("/fixture")
TREE = "a" * 40
TIP = "b" * 40
PARENT = "c" * 40


def reply(stdout=b"", *, status=0, stderr=b""):
    return CompletedProcess(("git",), status, stdout, stderr)


def repository_at(monkeypatch, format_=b"sha1"):
    def git(_repository, *args):
        return {
            ("check-ref-format", REF): b"",
            (
                "rev-parse",
                "--show-object-format",
                "--path-format=absolute",
                "--git-common-dir",
            ): format_ + b"\n/fixture/.git\n",
        }[args]

    with monkeypatch.context() as patches:
        patches.setattr(Repository, "_git", git)
        return Repository(ROOT, REF)


@pytest.fixture
def repository(monkeypatch):
    return repository_at(monkeypatch)


def test_delivery_reads_preserve_native_git_bytes_and_reflog_bound(
    repository, monkeypatch
):
    ref = "refs/heads/delivery"
    current = TIP.encode()
    previous = PARENT.encode()
    first = current + b"\0merge reviewed: Merge made by the strategy.\n"
    second = previous + b"\0commit: previously accepted\n"
    third = TREE.encode() + b"\0commit: earlier\n"
    commit = b"raw commit headers\n\nreviewed \xff\n\n"
    replies = {
        ("cat-file", "-t", TREE): b"tree\n",
        ("cat-file", "-t", PARENT): b"tag\n",
        ("cat-file", "commit", TIP): commit,
        ("rev-list", "--first-parent", TIP): current + b"\n" + previous + b"\n",
        ("reflog", "show", "--format=%H%x00%gs", ref): first + second + third,
        ("reflog", "show", "-n", "2", "--format=%H%x00%gs", ref): first + second,
    }
    monkeypatch.setattr(Repository, "_git", lambda _, *args: replies[args])

    assert repository.is_tree(TREE)
    assert not repository.is_tree(PARENT)
    assert repository.read_commit_object(TIP) == commit
    assert repository.first_parent_history(TIP) == [current, previous]
    assert repository.reflog_rows(ref) == (first + second + third).splitlines()
    assert repository.reflog_rows(ref, limit=2) == (first + second).splitlines()


@pytest.mark.parametrize("object_format", [b"sha1", b"sha256"])
def test_delivery_object_setup_keeps_selected_git_argv_and_path(
    monkeypatch, tmp_path, object_format
):
    repo = repository_at(monkeypatch, format_=object_format)
    read = getattr(repo, "delivery_object_directory", None)
    initialize = getattr(repo, "initialize_bare_object_store", None)
    assert callable(read) and callable(initialize)
    root = tmp_path / "scratch with spaces"
    calls = []
    raw = b"/fixture/folder with spaces/objects\n"

    def git(_repo, *args):
        calls.append(args)
        return raw if args[0] == "rev-parse" else b""

    monkeypatch.setattr(Repository, "_git", git)
    assert read() == "/fixture/folder with spaces/objects"
    initialize(root)

    assert calls == [
        ("rev-parse", "--path-format=absolute", "--git-path", "objects"),
        (
            "init",
            "--quiet",
            "--bare",
            f"--object-format={object_format.decode()}",
            str(root),
        ),
    ]


@pytest.mark.parametrize(
    ("method", "args", "kwargs", "argv", "stdin", "stdout", "expected"),
    [
        pytest.param(
            "write_commit_object",
            (b"tree bytes\n\nreviewed \xff  \n",),
            {},
            ("hash-object", "-w", "-t", "commit", "--stdin"),
            b"tree bytes\n\nreviewed \xff  \n",
            TIP.encode() + b"\n",
            TIP,
            id="write-commit",
        ),
        pytest.param(
            "pack_transformation_objects",
            (TIP,),
            {"previous_target": PARENT, "reviewed_head": TREE},
            ("pack-objects", "--stdout", "--revs"),
            f"{TIP}\n^{PARENT}\n^{TREE}\n".encode(),
            b"PACK\x00\xff",
            b"PACK\x00\xff",
            id="pack-reviewed-objects",
        ),
        pytest.param(
            "import_object_pack",
            (b"PACK\x00\xff",),
            {},
            ("index-pack", "--stdin"),
            b"PACK\x00\xff",
            b"pack fixture\n",
            None,
            id="install-object-pack",
        ),
    ],
)
def test_transformation_object_commands_preserve_exact_protocol_and_failure(
    repository, monkeypatch, method, args, kwargs, argv, stdin, stdout, expected
):
    operation = getattr(repository, method, None)
    assert callable(operation)
    calls = []
    replies = iter(
        (reply(stdout), reply(status=128, stderr=b"object operation refused"))
    )

    def run(_repository, *args, data=None, index=None):
        calls.append((args, data, index))
        return next(replies)

    monkeypatch.setattr(Repository, "_run", run)
    assert operation(*args, **kwargs) == expected
    with pytest.raises(
        GitCommandError, match=f"git {argv[0]} failed: object operation refused"
    ):
        operation(*args, **kwargs)

    assert calls == [(argv, stdin, None), (argv, stdin, None)]


def test_scoped_tree_names_preserve_git_arguments_and_strict_path_decoding(
    repository, monkeypatch
):
    directory = ".aitm/reviews/selected"
    names = getattr(repository, "tree_path_names_under", None)
    assert callable(names)
    calls = []
    path = f"{directory}/nested name ñ.md"
    replies = iter((path.encode("utf-8") + b"\0", b"bad-\xff\0"))

    def git(_repository, *args):
        calls.append(args)
        return next(replies)

    monkeypatch.setattr(Repository, "_git", git)
    assert names(TREE, directory) == (path,)
    with pytest.raises(UnicodeDecodeError):
        names(TREE, directory)
    assert (
        calls
        == [("ls-tree", "-r", "--name-only", "-z", TREE, "--", f"{directory}/")] * 2
    )


@pytest.mark.parametrize(
    "format_,length,other_length",
    [
        pytest.param(b"sha1", 40, 64, id="sha1"),
        pytest.param(b"sha256", 64, 40, id="sha256"),
    ],
)
def test_repository_uses_its_own_object_format(
    monkeypatch, format_, length, other_length
):
    repository = repository_at(monkeypatch, format_)
    assert repository.oid_length == length
    assert repository._oid("f" * length) == "f" * length
    with pytest.raises(ValueError, match="full Git object identity"):
        repository._oid("f" * other_length)


def test_repository_refuses_an_unrecognized_object_format(monkeypatch):
    with pytest.raises(ValueError, match="unsupported Git object format"):
        repository_at(monkeypatch, b"fixture")


def test_repository_metadata_preserves_common_path_bytes(tmp_path, monkeypatch):
    common = tmp_path / "common\ndirectory\n"
    physical = tmp_path / "physical repository"
    physical.mkdir()
    common.symlink_to(physical, target_is_directory=True)

    def git(_repository, *args):
        if args == ("check-ref-format", REF):
            return b""
        assert args == (
            "rev-parse",
            "--show-object-format",
            "--path-format=absolute",
            "--git-common-dir",
        )
        return b"sha256\n" + os.fsencode(common) + b"\n"

    monkeypatch.setattr(Repository, "_git", git)
    repository = Repository(tmp_path, REF)
    assert repository.identity == f"{physical.resolve()}:{REF}"
    assert repository.oid_length == 64


@pytest.mark.parametrize(
    "raw",
    (
        pytest.param(b"sha1", id="no-separator"),
        pytest.param(b"sha1\n/fixture/.git", id="no-terminator"),
        pytest.param(b"sha1\n\n", id="empty-directory"),
        pytest.param(b"sha1\nrelative/.git\n", id="relative-directory"),
        pytest.param(b"sha1\n/fixture/\0.git\n", id="nul-byte"),
    ),
)
def test_repository_refuses_malformed_discovery_output(tmp_path, monkeypatch, raw):
    def git(_repository, *args):
        if args == ("check-ref-format", REF):
            return b""
        assert args[0] == "rev-parse"
        return raw

    monkeypatch.setattr(Repository, "_git", git)
    with pytest.raises(GitCommandError, match="invalid repository discovery result"):
        Repository(tmp_path, REF)


def test_repository_refuses_an_explicit_tag_as_the_planning_target(monkeypatch):
    def unexpected_git(*_args):
        pytest.fail("invalid planning target should be refused before invoking Git")

    monkeypatch.setattr(Repository, "_git", unexpected_git)
    with pytest.raises(ValueError, match="fully qualified local branch"):
        Repository(ROOT, "refs/tags/planning")


def test_isolated_git_command_keeps_transport_environment_without_inheriting_repo_overrides(
    repository, monkeypatch
):
    repository_overrides = {
        "GIT_DIR",
        "GIT_COMMON_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_NAMESPACE",
        "GIT_PREFIX",
    }
    for key in repository_overrides:
        monkeypatch.setenv(key, "untrusted")
    monkeypatch.setenv("GIT_NO_REPLACE_OBJECTS", "0")
    monkeypatch.setenv("GIT_SSH_COMMAND", "fixture-transport")
    seen = {}

    def run(argv, *, input, env, capture_output, check):
        seen.update(
            argv=argv, input=input, env=env, capture_output=capture_output, check=check
        )
        return reply(b"output")

    monkeypatch.setattr(objects.subprocess, "run", run)
    index = ROOT / "private-index"
    result = repository._run("update-index", "--stdin", data=b"payload", index=index)

    assert result.stdout == b"output"
    assert seen["argv"] == (
        "git",
        "-C",
        os.fspath(repository.root),
        "update-index",
        "--stdin",
    )
    assert seen["input"] == b"payload" and seen["capture_output"] and not seen["check"]
    assert seen["env"]["GIT_INDEX_FILE"] == str(index)
    assert seen["env"]["GIT_NO_REPLACE_OBJECTS"] == "1"
    assert seen["env"]["GIT_SSH_COMMAND"] == "fixture-transport"
    assert (repository_overrides - {"GIT_INDEX_FILE"}).isdisjoint(seen["env"])
    assert os.environ["GIT_INDEX_FILE"] == "untrusted"


def test_batch_read_preserves_blob_bytes_and_distinguishes_missing_tree_and_empty(
    repository, monkeypatch
):
    raw = (
        f"{TREE}:.aitm/missing.md missing\n".encode()
        + f"{PARENT} tree 3\nxyz\n".encode()
        + f"{TIP} blob 4\n".encode()
        + b"x\x00\ny\n"
        + f"{PARENT} blob 0\n\n".encode()
    )

    def git(_repository, *args, data):
        assert args == ("cat-file", "--batch")
        assert (
            data
            == (
                f"{TREE}:.aitm/missing.md\n{TREE}:.aitm/subdir\n"
                f"{TREE}:.aitm/body.md\n{TREE}:.aitm/empty.md\n"
            ).encode()
        )
        return raw

    monkeypatch.setattr(Repository, "_git", git)
    assert repository.read_blobs(
        TREE, (".aitm/missing.md", ".aitm/subdir", ".aitm/body.md", ".aitm/empty.md")
    ) == {
        ".aitm/missing.md": None,
        ".aitm/subdir": None,
        ".aitm/body.md": b"x\x00\ny",
        ".aitm/empty.md": b"",
    }


@pytest.mark.parametrize(
    "response,diagnostic",
    [
        pytest.param(
            b"other-request missing\n",
            "unsupported planning object",
            id="missing-for-a-different-request",
        ),
        pytest.param(
            f"{TIP} commit 0\n\n".encode(),
            "unsupported planning object",
            id="commit-instead-of-tree-or-blob",
        ),
        pytest.param(
            f"{TIP} blob -1\n".encode(), "invalid object size", id="negative-frame-size"
        ),
        pytest.param(
            f"{TIP} blob 3\nxy".encode(),
            "incomplete Git batch object",
            id="truncated-frame",
        ),
        pytest.param(
            f"{TIP} blob 1\nxy".encode(),
            "incomplete Git batch object",
            id="missing-frame-delimiter",
        ),
        pytest.param(
            f"{TIP} blob 1\nx\nsurplus".encode(),
            "unexpected data",
            id="unrequested-frame",
        ),
    ],
)
def test_bad_batch_response_cannot_be_used_as_authoritative_blob_evidence(
    repository, monkeypatch, response, diagnostic
):
    monkeypatch.setattr(Repository, "_git", lambda *_args, **_kwargs: response)
    with pytest.raises(ValueError, match=diagnostic):
        repository.read_blobs(TREE, (".aitm/body.md",))


def test_empty_blob_request_does_not_start_a_batch_process(repository, monkeypatch):
    def unexpected_git(*_args, **_kwargs):
        pytest.fail("empty batch should not invoke Git")

    monkeypatch.setattr(Repository, "_git", unexpected_git)
    assert repository.read_blobs(TREE, ()) == {}


def test_tree_resolution_reports_missing_object_as_unknown_tree(
    repository, monkeypatch
):
    def run(_repository, *args):
        assert args == ("rev-parse", "--quiet", "--verify", f"{TIP}^{{tree}}")
        return reply(status=1)

    monkeypatch.setattr(Repository, "_run", run)
    with pytest.raises(UnknownTree, match="does not resolve to a local tree"):
        repository.read_tree(TIP)


def test_tree_resolution_preserves_command_failure_instead_of_reporting_absence(
    repository, monkeypatch
):
    def run(_repository, *args):
        assert args == ("rev-parse", "--quiet", "--verify", f"{TIP}^{{tree}}")
        return reply(status=128, stderr=b"object directory unreadable\n")

    monkeypatch.setattr(Repository, "_run", run)
    with pytest.raises(
        GitCommandError, match="rev-parse failed: object directory unreadable"
    ):
        repository.read_tree(TIP)


def test_tip_symbolic_ref_query_error_does_not_authorize_direct_ref_path(
    repository, monkeypatch
):
    def run(_repository, *args):
        assert args == ("symbolic-ref", "-q", REF)
        return reply(status=128, stderr=b"reference database unavailable\n")

    monkeypatch.setattr(Repository, "_run", run)
    with pytest.raises(
        GitCommandError, match="symbolic-ref failed: reference database unavailable"
    ):
        repository.tip()


def test_ref_failure_with_unchanged_tip_is_an_error_instead_of_competing_update(
    repository, monkeypatch
):
    def run(_repository, *args):
        assert args == ("update-ref", "--no-deref", REF, TIP, PARENT)
        return reply(status=128, stderr=b"unable to lock reference\n")

    monkeypatch.setattr(Repository, "_run", run)
    monkeypatch.setattr(
        Repository, "tip", lambda actual: Snapshot(actual.identity, PARENT, TREE)
    )
    with pytest.raises(
        GitCommandError, match="update-ref failed: unable to lock reference"
    ):
        repository.compare_and_swap(TIP, PARENT)


@pytest.mark.parametrize(
    "parents",
    [
        pytest.param(TIP, id="parentless-commit"),
        pytest.param(f"{TIP} {PARENT} {TREE}", id="merge-commit"),
    ],
)
def test_operation_commit_must_have_one_parent(repository, monkeypatch, parents):
    def git(_repository, *args):
        assert args == ("rev-list", "--parents", "-n", "1", TIP)
        return parents.encode() + b"\n"

    monkeypatch.setattr(Repository, "_git", git)
    with pytest.raises(
        ValueError, match="operation commit must have exactly one parent"
    ):
        repository.parent(Snapshot(repository.identity, TIP, TREE))


def test_operation_record_origin_is_read_from_the_pinned_revision(
    repository, monkeypatch
):
    path = ".aitm/operations/operation.json"
    origin = Snapshot(repository.identity, PARENT, TREE)

    def git(_repository, *args):
        assert args == ("log", "-1", "--format=%H", TIP, "--", path)
        return PARENT.encode() + b"\n"

    def read_tree(_repository, revision):
        assert revision == PARENT
        return origin

    monkeypatch.setattr(Repository, "_git", git)
    monkeypatch.setattr(Repository, "read_tree", read_tree)
    assert (
        repository.record_origin(Snapshot(repository.identity, TIP, TREE), path)
        == origin
    )


def test_replay_history_preserves_range_order_and_subject_bytes(
    repository, monkeypatch
):
    calls = []
    revisions = ("rev-list", "--first-parent", "--reverse", f"{PARENT}..{TIP}")
    subject = ("show", "-s", "--format=%s", TIP)

    def git(_repository, *args):
        calls.append(args)
        return {
            revisions: f"{TREE}\n{TIP}\n".encode(),
            subject: "AITM operation naïve \n\n".encode(),
        }[args]

    monkeypatch.setattr(Repository, "_git", git)
    assert repository.replay_revisions(PARENT, TIP) == [TREE, TIP]
    assert repository.commit_subject(TIP) == "AITM operation naïve "
    assert calls == [revisions, subject]


def test_subtree_oid_reads_the_literal_tree_coordinate(repository, monkeypatch):
    path = ".aitm/drafts/a ü folder"
    calls = []

    def git(_repository, *args):
        calls.append(args)
        if args[-1].endswith("/missing"):
            raise GitCommandError("rev-parse", b"missing pinned subtree")
        return f" {PARENT}\n".encode()

    monkeypatch.setattr(Repository, "_git", git)
    assert repository.subtree_oid(TREE, path) == PARENT
    with pytest.raises(GitCommandError, match="missing pinned subtree"):
        repository.subtree_oid(TREE, path + "/missing")
    assert calls == [
        ("rev-parse", f"{TREE}:{path}"),
        ("rev-parse", f"{TREE}:{path}/missing"),
    ]


@pytest.mark.parametrize("format_,width", [(b"sha1", 40), (b"sha256", 64)])
def test_retain_ref_preserves_native_creation_and_exact_readback(
    monkeypatch, format_, width
):
    repository = repository_at(monkeypatch, format_)
    name = "refs/aitm/publication/fixture"
    oid = "d" * width
    native_status = iter((0, 1, 1, 1))
    observations = iter((oid.encode() + b"\n", b"other\n", None))
    calls = []

    def run(_repository, *args):
        calls.append(args)
        return reply(status=next(native_status))

    def git(_repository, *args):
        calls.append(args)
        observed = next(observations)
        if observed is None:
            raise GitCommandError("show-ref", b"ref disappeared")
        return observed

    monkeypatch.setattr(Repository, "_run", run)
    monkeypatch.setattr(Repository, "_git", git)
    assert repository.retain_ref_at_object(name, oid)
    assert repository.retain_ref_at_object(name, oid)
    assert not repository.retain_ref_at_object(name, oid)
    with pytest.raises(GitCommandError, match="show-ref failed: ref disappeared"):
        repository.retain_ref_at_object(name, oid)
    create = ("update-ref", "--no-deref", name, oid, "0" * width)
    readback = ("show-ref", "--hash", "--verify", name)
    assert calls == [create, create, readback, create, readback, create, readback]


def test_selected_validation_uses_exact_git_history_and_preserves_error_bytes(
    repository, monkeypatch
):
    operations = {
        ("ls-tree", "-r", "-z", "--full-tree", TREE): b"tree framing\0",
        ("cat-file", "commit", TIP): (
            f"tree {TREE}\nparent {PARENT}\n\n".encode() + b"parent ignored\n"
        ),
        ("rev-parse", "--is-shallow-repository"): b"true\n",
        ("rev-parse", "--verify", "refs/heads/main^{commit}"): PARENT.encode() + b"\n",
        ("rev-list", "--reverse", "--topo-order", "--parents", TIP): (
            f"{PARENT}\n{TIP} {PARENT}\n".encode()
        ),
        ("show", "-s", "--format=%B", TIP): b"root marker\n\n",
    }
    calls = []

    def git(_repository, *args):
        calls.append(args)
        return operations[args]

    def merge_base(_repository, *args):
        assert args == ("merge-base", TIP, PARENT)
        return reply(status=2, stderr=b"corrupt native ancestry")

    monkeypatch.setattr(Repository, "_git", git)
    monkeypatch.setattr(Repository, "_run", merge_base)
    assert repository.read_tree_entries(TREE) == b"tree framing\0"
    assert repository.commit_header_parents(TIP) == (PARENT,)
    assert repository.is_shallow()
    assert repository.resolve_commit_ref("refs/heads/main") == PARENT
    assert repository.history_with_parents(TIP) == [[PARENT], [TIP, PARENT]]
    assert repository.read_commit_message(TIP) == b"root marker\n\n"
    assert calls == list(operations)
    with pytest.raises(
        GitCommandError, match="merge-base failed: corrupt native ancestry"
    ):
        repository.has_common_ancestor(TIP, PARENT)


@pytest.mark.parametrize(
    "changed,observed",
    [
        pytest.param(b".aitm/undeclared.md\x00", None, id="unapproved-path"),
        pytest.param(b".aitm/approved.md\x00", b"wrong", id="unapproved-content"),
    ],
)
def test_staging_mismatch_stops_before_building_a_commit(
    repository, monkeypatch, changed, observed
):
    path = ".aitm/approved.md"
    base = Snapshot(repository.identity, TIP, TREE)
    monkeypatch.setattr(
        objects,
        "TemporaryDirectory",
        lambda **_kwargs: nullcontext("/fixture/isolated"),
    )

    def git(_repository, command, *_args, **_kwargs):
        assert command != "commit-tree"
        return {
            "read-tree": b"",
            "hash-object": TIP.encode() + b"\n",
            "update-index": b"",
            "write-tree": PARENT.encode() + b"\n",
            "diff-tree": changed,
        }[command]

    def read_blobs(_repository, tree, paths):
        assert observed is not None, (
            "an unapproved path was already sufficient to reject"
        )
        assert tree == PARENT and paths == (path,)
        return {path: observed}

    monkeypatch.setattr(Repository, "_git", git)
    monkeypatch.setattr(Repository, "read_blobs", read_blobs)
    with pytest.raises(
        ValueError, match="staged Git tree differs from the approved writes"
    ):
        repository.create_commit(base, {path: b"approved"}, "approved")


@pytest.mark.parametrize("width", [40, 64])
def test_read_history_commits_keeps_pinned_tree_and_physical_parents(
    monkeypatch, width
):
    repository = repository_at(
        monkeypatch, format_=b"sha1" if width == 40 else b"sha256"
    )
    tree, tip, parent = (part * width for part in "abc")
    payload = (
        f"tree {tree}\nparent {parent}\ngpgsig stub\n parent ignored\n\n"
        "parent ignored in the message\n"
    ).encode()

    def git(_repository, *args, data):
        assert args == ("--no-lazy-fetch", "cat-file", "--batch-command")
        assert data == f"contents {tip}\ninfo {tip}^{{tree}}\n".encode()
        return (
            f"{tip} commit {len(payload)}\n".encode()
            + payload
            + b"\n"
            + f"{tree} tree 0\n".encode()
        )

    monkeypatch.setattr(Repository, "_git", git)
    assert repository.read_history_commits((tip,)) == (
        (Snapshot(repository.identity, tip, tree), (parent,)),
    )


@pytest.mark.parametrize(
    "fault", ["missing", "wrong-type", "wrong-id", "truncated", "extra", "unsupported"]
)
def test_read_history_commits_defers_unusable_batches_to_individual_reads(
    repository, monkeypatch, fault
):
    payload = f"tree {TREE}\nparent {PARENT}\n\n".encode()
    commit = f"{TIP} commit {len(payload)}\n".encode() + payload + b"\n"
    tree = f"{TREE} tree 0\n".encode()
    second = "d" * 40

    def git(_repository, *args, data):
        if fault == "unsupported":
            raise GitCommandError("cat-file", b"unrecognized option")
        broken = {
            "missing": f"{second} missing\n".encode(),
            "wrong-type": f"{second} blob 0\n\n".encode(),
            "wrong-id": commit + tree,
            "truncated": f"{second} commit {len(payload)}\n".encode() + payload[:5],
            "extra": f"{second} commit {len(payload)}\n".encode()
            + payload
            + b"\n"
            + tree
            + b"extra",
        }
        return commit + tree + broken[fault]

    monkeypatch.setattr(Repository, "_git", git)
    assert repository.read_history_commits((TIP, second)) is None
