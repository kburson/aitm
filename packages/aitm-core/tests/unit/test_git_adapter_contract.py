"""Cover Python's Git process contract with controlled subprocess replies."""

from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from pydantic import ValidationError

from aitm_core.graduation import GraduationConflict, GraduationService
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
    StoreAnchor,
)
from aitm_core.models.events import EventActor
from aitm_core.models.identity import DraftSource
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    RelatedWriteSet,
)
from aitm_core.providers.backlog import IdentityReservation, IdentityResult, IssueRef
from aitm_core.providers.identity import (
    DispatchClaim,
    IdentityAuthority,
    IdentityConflict,
    IssuedRecord,
    IssueOwner,
    ReservationRecord,
    _State,
    _View,
)
from aitm_core.providers.local import LocalBacklog
from aitm_core.services import CommandService
from aitm_core.store import fetch, objects, publication
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import _direct_ref
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import (
    GitCommandError,
    NonDirectRef,
    Repository,
    UnknownTree,
)
from aitm_core.store.publication import Publisher, ReplayConflict
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.c20 import Issuer, plan_entry
from tests.support.memory_refs import MemoryRefs

BEFORE = "a" * 40
AFTER = "b" * 40


@pytest.fixture
def git_process(tmp_path, monkeypatch):
    calls = []
    replies = iter(((0, b"", b""), (0, b"sha1\n/fixture/git\n", b"")))

    def run(argv, **kwargs):
        options = dict(kwargs)
        options["env"] = {
            key: value for key, value in kwargs["env"].items() if key.startswith("GIT_")
        }
        calls.append((tuple(argv), options))
        status, stdout, stderr = next(replies)
        return CompletedProcess(argv, status, stdout, stderr)

    monkeypatch.setattr(objects.subprocess, "run", run)
    repo = Repository(tmp_path, PLANNING)
    calls.clear()

    def respond(*values):
        nonlocal replies
        replies = iter(values)

    return repo, calls, respond


@pytest.mark.parametrize(
    ("method", "args", "options", "argv", "records"),
    [
        pytest.param(
            "read_worktree_records",
            (),
            {},
            ("worktree", "list", "--porcelain", "-z"),
            b"worktree /some path\nnext\0detached\0\0",
            id="worktree",
        ),
        pytest.param(
            "read_index_status_records",
            (),
            {},
            ("ls-files", "-v", "-z"),
            b"S skipped\0h assumed\0H regular\0",
            id="index",
        ),
        pytest.param(
            "read_tree_entries",
            (BEFORE,),
            {"full_tree": False},
            ("ls-tree", "-r", "-z", BEFORE),
            b"100755 blob object\tbin/tool\0",
            id="tree",
        ),
        pytest.param(
            "read_cached_and_untracked_names",
            (),
            {},
            ("ls-files", "--cached", "--others", "-z"),
            b"ignored fixture\0uncached name\0cached name\0",
            id="untracked",
        ),
    ],
)
def test_capture_inventory_preserves_git_arguments_bytes_and_errors(
    git_process, method, args, options, argv, records
):
    repo, calls, respond = git_process
    read = getattr(repo, method, None)
    assert callable(read)
    respond((0, records, b""), (128, b"", b"inventory unavailable\n"))

    assert read(*args, **options) == records
    with pytest.raises(
        GitCommandError, match=f"git {argv[0]} failed: inventory unavailable"
    ):
        read(*args, **options)
    assert [command[3:] for command, _ in calls] == [argv, argv]


@pytest.mark.parametrize(
    ("method", "args", "argv", "stdout", "expected"),
    [
        pytest.param(
            "read_changed_path_records",
            (BEFORE, AFTER),
            (
                "diff-tree",
                "-r",
                "--no-renames",
                "--no-commit-id",
                "--name-only",
                "-z",
                BEFORE,
                AFTER,
            ),
            b"nested/name\xff\0two\nlines\0",
            b"nested/name\xff\0two\nlines\0",
            id="changed-paths",
        ),
        pytest.param(
            "read_ref_names",
            ("refs/aitm/recovery/repair",),
            ("for-each-ref", "--format=%(refname)", "refs/aitm/recovery/repair"),
            b"refs/aitm/recovery/repair/z\nrefs/aitm/recovery/repair/a\n",
            ("refs/aitm/recovery/repair/z", "refs/aitm/recovery/repair/a"),
            id="recovery-refs",
        ),
        pytest.param(
            "write_commit_with_parent",
            (BEFORE, AFTER, "AITM forward repair operation"),
            ("commit-tree", BEFORE, "-p", AFTER, "-m", "AITM forward repair operation"),
            b"commit oid\n",
            b"commit oid\n",
            id="repair-commit",
        ),
    ],
)
def test_repair_git_preserves_exact_invocation_and_output(
    git_process, method, args, argv, stdout, expected
):
    repo, calls, respond = git_process
    operation = getattr(repo, method, None)
    assert callable(operation)
    respond((0, stdout, b""), (128, b"", b"repair command failed"))

    assert operation(*args) == expected
    with pytest.raises(
        GitCommandError, match=f"git {argv[0]} failed: repair command failed"
    ):
        operation(*args)
    assert [command[3:] for command, _ in calls] == [argv, argv]


def test_git_launch_binds_repository_input_and_selected_index(git_process, monkeypatch):
    repo, calls, respond = git_process
    monkeypatch.setenv("GIT_DIR", "/caller/repo")
    monkeypatch.setenv("GIT_WORK_TREE", "/caller/worktree")
    monkeypatch.setenv("GIT_INDEX_FILE", "/caller/index")
    monkeypatch.setenv("GIT_TRACE2_EVENT", "/fixture/trace")
    index = repo.root / "index"
    respond((0, b"object\n", b""))

    assert (
        repo._git("hash-object", "--stdin", data=b"draft", index=index) == b"object\n"
    )
    ((argv, options),) = calls
    assert argv == ("git", "-C", str(repo.root), "hash-object", "--stdin")
    assert options["input"] == b"draft"
    assert options["capture_output"] is True and options["check"] is False
    env = options["env"]
    assert {"GIT_DIR", "GIT_WORK_TREE"}.isdisjoint(env)
    assert env["GIT_INDEX_FILE"] == str(index)
    assert env["GIT_NO_REPLACE_OBJECTS"] == "1"
    assert env["GIT_TRACE2_EVENT"] == "/fixture/trace"


def test_git_launch_uses_selected_runtime_for_bootstrap_and_pinned_reads(
    git_process, monkeypatch
):
    default_repo, calls, respond = git_process
    root = default_repo.root
    executable = root / "git builds" / "git"
    overrides = {
        "GIT_CONFIG_GLOBAL": str(root / "selected-config"),
        "GIT_DIR": str(root / "profile-repo"),
        "GIT_NO_REPLACE_OBJECTS": "0",
    }
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(root / "ambient-config"))
    monkeypatch.setenv("GIT_WORK_TREE", str(root / "ambient-worktree"))
    profile = objects.GitRuntimeProfile(executable=executable, environment=overrides)
    overrides["GIT_CONFIG_GLOBAL"] = str(root / "mutated-config")
    message = "aitm-planning-root: v1"
    respond(
        (0, b"", b""),
        (0, b"sha1\n/fixture/git\n", b""),
        (0, AFTER.encode() + b"\n", b""),
        (0, BEFORE.encode() + b"\n", b""),
        (0, AFTER.encode() + b"\n", b""),
    )
    repo = Repository(root, PLANNING, profile=profile)
    monkeypatch.setenv("GIT_TRACE2_EVENT", str(root / "trace.jsonl"))

    assert repo.create_empty_root(message) == Snapshot(repo.identity, BEFORE, AFTER)
    assert repo.read_tree(BEFORE) == Snapshot(repo.identity, BEFORE, AFTER)
    assert [argv for argv, _ in calls] == [
        (str(executable), "-C", str(repo.root), *args)
        for args in (
            ("check-ref-format", PLANNING),
            (
                "rev-parse",
                "--show-object-format",
                "--path-format=absolute",
                "--git-common-dir",
            ),
            ("mktree",),
            ("commit-tree", AFTER, "-m", message),
            ("rev-parse", "--quiet", "--verify", f"{BEFORE}^{{tree}}"),
        )
    ]
    assert calls[2][1]["input"] == b""
    assert calls[3][1]["input"] is None
    for _, options in calls:
        env = options["env"]
        assert env["GIT_CONFIG_GLOBAL"] == str(root / "selected-config")
        assert env["GIT_NO_REPLACE_OBJECTS"] == "1"
        assert {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}.isdisjoint(env)
    assert calls[-1][1]["env"]["GIT_TRACE2_EVENT"] == str(root / "trace.jsonl")


def test_git_runtime_profile_requires_an_absolute_selected_binary():
    with pytest.raises(ValueError, match="absolute"):
        objects.GitRuntimeProfile(executable=Path("custom/git"))


def test_git_error_keeps_the_command_and_decoded_stderr(git_process):
    repo, _, respond = git_process
    respond((128, b"", b" bad object \xff\n"))

    with pytest.raises(GitCommandError, match="git cat-file failed: bad object �"):
        repo._git("cat-file", "-t", AFTER)


def test_policy_git_reads_the_exact_direct_ref_and_object_kind(git_process):
    repo, calls, respond = git_process
    respond(
        (1, b"", b""),
        (0, BEFORE.encode() + b"\n", b""),
        (0, b"commit\n", b""),
        (0, b"tag\n", b""),
        (0, b"", b""),
    )
    assert repo.require_direct_ref(DEFAULT) == BEFORE
    assert repo.is_commit(BEFORE)
    assert not repo.is_commit(AFTER)
    repo.validate_ref_name(PLANNING)
    assert [argv[3:] for argv, _ in calls] == [
        ("symbolic-ref", "-q", DEFAULT),
        ("show-ref", "--verify", "--hash", DEFAULT),
        ("cat-file", "-t", BEFORE),
        ("cat-file", "-t", AFTER),
        ("check-ref-format", PLANNING),
    ]


@pytest.mark.parametrize("status", [0, 128])
def test_policy_git_refuses_unproven_direct_refs_before_readback(git_process, status):
    repo, calls, respond = git_process
    respond((status, b"", b""))
    with pytest.raises(NonDirectRef):
        repo.require_direct_ref("HEAD")
    assert not calls
    with pytest.raises(NonDirectRef):
        repo.require_direct_ref(DEFAULT)
    assert [argv[3:] for argv, _ in calls] == [("symbolic-ref", "-q", DEFAULT)]


def test_git_exact_recovery_ref_preserves_native_resolution_and_error(git_process):
    repo, calls, respond = git_process
    alias = "refs/aitm/recovery/alias"
    missing = "refs/aitm/recovery/missing"
    respond(
        (0, BEFORE.encode() + b"\n", b""),
        (128, b"", b"missing"),
        (0, BEFORE.encode() + b"\n", b""),
        (128, b"\xff", b"missing"),
        (0, AFTER.encode() + b"\n", b""),
        (128, b"", b"bad tree"),
    )

    assert repo.read_exact_ref(alias) == BEFORE
    with pytest.raises(GitCommandError, match="git show-ref failed: missing"):
        repo.read_exact_ref(missing)
    assert repo.try_read_exact_ref(alias) == BEFORE
    assert repo.try_read_exact_ref(missing) is None
    assert repo.commit_tree_oid(BEFORE) == AFTER
    with pytest.raises(GitCommandError, match="git rev-parse failed: bad tree"):
        repo.commit_tree_oid(AFTER)

    assert [argv[3:] for argv, _ in calls] == [
        ("show-ref", "--verify", "--hash", alias),
        ("show-ref", "--verify", "--hash", missing),
        ("show-ref", "--verify", "--hash", alias),
        ("show-ref", "--verify", "--hash", missing),
        ("rev-parse", f"{BEFORE}^{{tree}}"),
        ("rev-parse", f"{AFTER}^{{tree}}"),
    ]


@pytest.mark.parametrize(
    ("mode", "returned_path", "expected"),
    [
        (b"100644", b"committed.toml\0", True),
        (b"100755", b"committed.toml\0", True),
        (b"120000", b"committed.toml\0", False),
        (b"100644", b"other.toml\0", False),
        (b"100644", b"committed.toml", False),
    ],
)
def test_policy_git_requires_the_literal_regular_tree_entry(
    git_process, mode, returned_path, expected
):
    repo, calls, respond = git_process
    entry = b" ".join((mode, b"blob", AFTER.encode())) + b"\t" + returned_path
    respond((0, entry, b""))
    assert repo.has_regular_blob(BEFORE, "committed.toml") is expected
    assert [argv[3:] for argv, _ in calls] == [
        ("--literal-pathspecs", "ls-tree", "-z", BEFORE, "--", "committed.toml")
    ]


@pytest.mark.parametrize(
    ("exit_status", "observed", "expected"),
    [(0, None, True), (1, AFTER, False), (1, BEFORE, GitCommandError)],
)
def test_compare_and_swap_uses_exact_ref_and_distinguishes_failure(
    git_process, monkeypatch, exit_status, observed, expected
):
    repo, calls, respond = git_process
    respond((exit_status, b"", b"cannot update ref"))

    def tip(_repo):
        assert observed is not None
        return Snapshot(repo.identity, observed, "c" * 40)

    monkeypatch.setattr(Repository, "tip", tip)
    if expected is GitCommandError:
        with pytest.raises(GitCommandError, match="update-ref failed"):
            repo.compare_and_swap(AFTER, BEFORE)
    else:
        assert repo.compare_and_swap(AFTER, BEFORE) is expected
    assert [argv[3:] for argv, _ in calls] == [
        ("update-ref", "--no-deref", PLANNING, AFTER, BEFORE)
    ]


@pytest.mark.parametrize(
    ("exit_status", "expected"), [(0, True), (1, False), (128, None)]
)
def test_repository_queries_only_exact_ancestry_and_distinguishes_missing_evidence(
    git_process, exit_status, expected
):
    repo, calls, respond = git_process
    respond((exit_status, b"", b""))

    assert repo.is_ancestor(BEFORE, AFTER) is expected
    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
    ]


def test_publisher_refuses_unknown_ancestry_before_attempting_push(git_process):
    repo, calls, respond = git_process
    respond((128, b"", b"object unavailable"))

    with pytest.raises(ReplayConflict, match="must extend the observed shared tip"):
        publisher_for(repo)._push(AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
    ]


def publisher_for(repo):
    store = SimpleNamespace(store_uuid="fixture", planning_remote="origin")
    return Publisher(SimpleNamespace(repository=repo, store=store))


@pytest.mark.parametrize(
    ("exit_status", "flag", "destination", "expected"),
    [
        (0, " ", PLANNING, "acknowledged"),
        (0, "=", PLANNING, "acknowledged"),
        (0, "*", PLANNING, "acknowledged"),
        (1, "!", PLANNING, "rejected"),
        (1, "", PLANNING, "unconfirmed"),
        (0, " ", DEFAULT, "unconfirmed"),
        (0, "!", PLANNING, "unconfirmed"),
    ],
)
def test_push_decodes_only_the_selected_ref_status(
    git_process, exit_status, flag, destination, expected
):
    from aitm_core.store.remote import GitRemoteAdapter

    repo, calls, respond = git_process
    endpoint = "/fixture/remote with spaces\nand-newline"
    output = f"{flag}\t{AFTER}:{destination}\tstatus text\n".encode() if flag else b""
    respond((0, (endpoint + "\n").encode(), b""), (exit_status, output, b""))

    assert GitRemoteAdapter(repo).push_with_lease("origin", AFTER, BEFORE) == expected
    assert [argv[3:] for argv, _ in calls] == [
        ("remote", "get-url", "--", "origin"),
        (
            "push",
            "--porcelain",
            f"--force-with-lease={PLANNING}:{BEFORE}",
            "--",
            endpoint,
            f"{AFTER}:{PLANNING}",
        ),
    ]


def test_push_creation_lease_preserves_the_absent_expected_ref(git_process):
    from aitm_core.store.remote import GitRemoteAdapter

    repo, calls, respond = git_process
    respond((0, b"/fixture/remote\n", b""), (0, b"", b""))

    assert (
        GitRemoteAdapter(repo).push_with_lease("origin", AFTER, None) == "unconfirmed"
    )
    assert calls[-1][0][5] == f"--force-with-lease={PLANNING}:"


def test_publisher_delegates_checked_ancestry_to_the_typed_push(
    git_process, monkeypatch
):
    repo, calls, respond = git_process
    publisher = publisher_for(repo)
    pushes = []

    class FakeRemote:
        def __init__(self, repository):
            assert repository is repo

        def push_with_lease(self, route, tip, expected):
            pushes.append((route, tip, expected))
            return "rejected"

    monkeypatch.setattr(publication, "GitRemoteAdapter", FakeRemote)
    respond((0, b"", b""))

    assert publisher._push(AFTER, BEFORE) == "rejected"
    assert pushes == [("origin", AFTER, BEFORE)]
    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
    ]


def test_publisher_refuses_non_ancestral_update_before_transport(git_process):
    repo, calls, respond = git_process
    publisher = publisher_for(repo)
    respond((1, b"", b""))

    with pytest.raises(ReplayConflict, match="must extend the observed shared tip"):
        publisher._push(AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER)
    ]


def test_cat_file_preserves_exact_selectors_and_parses_binary_responses(git_process):
    repo, calls, respond = git_process
    tree = AFTER
    paths = ("space here", "missing", "subtree")
    body = b"binary\x00line\n"
    respond(
        (
            0,
            b"".join(
                (
                    f"{BEFORE} blob {len(body)}\n".encode(),
                    body,
                    b"\n",
                    f"{tree}:missing missing\n{BEFORE} tree 0\n\n".encode(),
                )
            ),
            b"",
        )
    )
    assert repo.read_blobs(tree, paths) == {
        "space here": body,
        "missing": None,
        "subtree": None,
    }
    ((argv, options),) = calls
    assert argv[3:] == ("cat-file", "--batch")
    assert options["input"] == b"".join(f"{tree}:{path}\n".encode() for path in paths)
    with pytest.raises(ValueError, match="normalized repository-relative"):
        repo.read_blobs(tree, ("line\nbreak",))
    assert len(calls) == 1


@pytest.mark.parametrize("raw", [b"invalid\n", f"{BEFORE} blob 4\nxx".encode()])
def test_cat_file_refuses_malformed_or_incomplete_frames(git_process, raw):
    repo, _, respond = git_process
    respond((0, raw, b""))
    with pytest.raises(ValueError, match="unsupported|incomplete"):
        repo.read_blobs(AFTER, ("custody.jsonl",))


@pytest.mark.parametrize(
    ("status", "stdout", "expected"),
    [
        (0, BEFORE.encode() + b"\n", BEFORE),
        (1, b"", None),
        (0, b"not an object id\n", ValueError),
    ],
)
def test_candidate_ref_uses_exact_direct_oid(git_process, status, stdout, expected):
    repo, calls, respond = git_process
    respond((1, b"", b""), (status, stdout, b""))
    if expected is ValueError:
        with pytest.raises(ValueError, match="full Git object"):
            _direct_ref(repo, PLANNING)
    else:
        assert _direct_ref(repo, PLANNING) == expected
    assert [argv[3:] for argv, _ in calls] == [
        ("symbolic-ref", "-q", PLANNING),
        ("rev-parse", "--verify", "--quiet", PLANNING),
    ]


def test_symbolic_reference_does_not_resolve_as_candidate(git_process):
    repo, calls, respond = git_process
    respond((0, b"refs/heads/other\n", b""))
    with pytest.raises(ValidationRejected, match="must be direct"):
        _direct_ref(repo, PLANNING)
    assert [argv[3:] for argv, _ in calls] == [("symbolic-ref", "-q", PLANNING)]


@pytest.mark.parametrize("status", [0, 1])
def test_candidate_tree_resolves_exact_pinned_commit(git_process, status):
    repo, calls, respond = git_process
    respond((status, AFTER.encode() + b"\n" if not status else b"", b""))
    if status:
        with pytest.raises(UnknownTree):
            repo.read_tree(BEFORE)
    else:
        assert repo.read_tree(BEFORE).tree == AFTER
    assert [argv[3:] for argv, _ in calls] == [
        ("rev-parse", "--quiet", "--verify", f"{BEFORE}^{{tree}}"),
    ]


@pytest.mark.parametrize("layer", ["scripted-subprocess", "memory"])
@pytest.mark.parametrize(
    ("initial", "expected", "advances"),
    [
        (BEFORE, BEFORE, True),
        (AFTER, BEFORE, False),
        (None, "0" * 40, True),
        (None, BEFORE, False),
    ],
)
def test_expected_old_contract(git_process, layer, initial, expected, advances):
    repo, calls, respond = git_process
    new = "c" * 40
    memory = MemoryRefs({PLANNING: initial} if initial else {})
    if layer == "memory":

        def action():
            return memory.compare_and_swap(PLANNING, new, expected)
    else:
        replies = [(0 if advances else 128, b"", b"update rejected")]
        if not advances:
            replies.append((1, b"", b""))
            if initial is None:
                replies.append((128, b"", b"unknown ref"))
            else:
                replies.extend(
                    ((0, initial.encode() + b"\n", b""), (0, b"d" * 40 + b"\n", b""))
                )
        respond(*replies)

        def action():
            return repo.compare_and_swap(new, expected)

    if initial is None and not advances:
        with pytest.raises(GitCommandError, match="rev-parse"):
            action()
    else:
        assert action() is advances
    if layer == "memory":
        assert memory.refs.get(PLANNING) == (new if advances else initial)
        assert memory.updates == int(advances)
    else:
        mutations = [argv[3:] for argv, _ in calls if argv[3] == "update-ref"]
        assert mutations == [("update-ref", "--no-deref", PLANNING, new, expected)]
        if not advances:
            assert any(
                argv[3:] == ("rev-parse", "--verify", f"{PLANNING}^{{commit}}")
                for argv, _ in calls
            )


@pytest.mark.parametrize("status", [0, 2, 128])
def test_fetch_classifies_exact_remote_exit_and_controls_ref_writes(
    git_process, status, monkeypatch
):
    repo, calls, respond = git_process
    endpoint = "/fixture/remote with spaces"
    candidate = "refs/aitm/candidates/planning-attempt"
    monkeypatch.setattr(fetch, "uuid4", lambda: SimpleNamespace(hex="attempt"))
    replies = [(0, f"{endpoint}\n".encode(), b"")]
    if not status:
        replies.extend(
            (
                (0, f"{BEFORE}\t{PLANNING}\n".encode(), b""),
                (0, b"", b""),
                (0, f"{candidate}\0{BEFORE}\0\n".encode(), b""),
            )
        )
    else:
        replies.append(
            (status, b"", b"fatal: repository is unavailable" if status == 128 else b"")
        )
    respond(*replies)
    result = fetch._fetch(repo, "origin", PLANNING, "planning")
    argv = [call[0][3:] for call in calls]
    assert argv[:2] == [
        ("remote", "get-url", "--", "origin"),
        ("ls-remote", "--refs", "--exit-code", "--", endpoint, PLANNING),
    ]
    if status == 128:
        assert (
            result.observation is None
            and result.reason == "cannot observe anchored planning remote"
        )
    elif status == 2:
        assert result.observation.observed_commit is None
    else:
        assert result.observation.observed_commit == BEFORE and result.ref == candidate
        assert argv[2][-3:] == ("--", endpoint, f"+{PLANNING}:{candidate}")
        assert argv[3] == candidate_listing(candidate)
    assert len(argv) == (4 if not status else 2)


def candidate_listing(candidate):
    return (
        "for-each-ref",
        "--count=1",
        "--format=%(refname)%00%(objectname)%00%(symref)",
        "--",
        candidate,
    )


@pytest.mark.parametrize(
    ("status", "raw", "disposition"),
    [
        (2, b"", "missing"),
        (128, b"", "unavailable"),
        (0, b"wrong refs/heads/records\n", "invalid"),
    ],
)
def test_typed_remote_observation_refuses_unusable_replies(
    git_process, status, raw, disposition
):
    from aitm_core.store.remote import GitRemoteAdapter

    repo, calls, respond = git_process
    endpoint = "/fixture/remote with spaces"
    respond(
        (0, f"{endpoint}\n".encode(), b""),
        (status, raw, b"untrusted stderr"),
    )
    assert GitRemoteAdapter(repo).observe_ref("origin", PLANNING) == disposition
    assert [argv[3] for argv, _ in calls] == ["remote", "ls-remote"]


@pytest.mark.parametrize("failure", [None, "remote", "ls-remote"])
def test_default_head_reads_exact_configured_url_and_preserves_git_errors(
    git_process, failure
):
    from aitm_core.store.remote import GitRemoteAdapter

    repo, calls, respond = git_process
    read = getattr(GitRemoteAdapter(repo), "read_default_head", None)
    assert callable(read)
    endpoint = "/fixture/two spaces ñ"
    advertisement = (
        b"ref: refs/heads/release/next\tHEAD\n" + BEFORE.encode() + b"\tHEAD\n"
    )
    replies = {
        None: ((0, endpoint.encode() + b"\n\n", b""), (0, advertisement, b"")),
        "remote": ((2, b"", b"no configured endpoint"),),
        "ls-remote": (
            (0, endpoint.encode() + b"\n\n", b""),
            (128, b"", b"no default advertisement"),
        ),
    }
    respond(*replies[failure])
    if failure is None:
        assert read("code") == advertisement
    else:
        with pytest.raises(GitCommandError, match=f"git {failure} failed:"):
            read("code")

    expected = [("remote", "get-url", "--", "code")]
    if failure != "remote":
        expected.append(("ls-remote", "--symref", "--", endpoint, "HEAD"))
    assert [argv[3:] for argv, _ in calls] == expected


def test_remote_observation_validates_distinct_ref_and_nontrivial_route(git_process):
    from aitm_core.store.remote import ExactRemoteRef, GitRemoteAdapter

    repo, calls, respond = git_process
    target, route, endpoint = (
        "refs/heads/nondefault+ref",
        "team/deployed+route",
        "/fixture",
    )
    respond(
        (0, b"", b""),
        (0, b"", b""),
        (0, f"{endpoint}\n".encode(), b""),
        (0, f"{BEFORE}\t{target}\n".encode(), b""),
    )
    assert GitRemoteAdapter(repo).observe_ref(route, target) == ExactRemoteRef(
        endpoint, target, BEFORE
    )
    assert [argv[3:] for argv, _ in calls] == [
        ("check-ref-format", f"refs/remotes/{route}/HEAD"),
        ("check-ref-format", target),
        ("remote", "get-url", "--", route),
        ("ls-remote", "--refs", "--exit-code", "--", endpoint, target),
    ]


def test_typed_fetch_refuses_a_moved_candidate_ref(git_process):
    from aitm_core.store.remote import ExactRemoteRef, GitRemoteAdapter

    repo, calls, respond = git_process
    endpoint = "/fixture/remote with spaces"
    candidate = "refs/aitm/candidates/planning-drift"
    respond((0, b"", b""), (0, f"{candidate}\0{AFTER}\0\n".encode(), b""))
    assert not GitRemoteAdapter(repo).fetch_candidate(
        ExactRemoteRef(endpoint, PLANNING, BEFORE), candidate
    )
    assert [argv[3:] for argv, _ in calls] == [
        (
            "-c",
            "fetch.prune=false",
            "-c",
            "fetch.pruneTags=false",
            "fetch",
            "--no-tags",
            "--no-recurse-submodules",
            "--no-write-fetch-head",
            "--no-auto-maintenance",
            "--refmap=",
            "--",
            endpoint,
            f"+{PLANNING}:{candidate}",
        ),
        candidate_listing(candidate),
    ]


@pytest.mark.parametrize(
    ("reply", "fallback", "error"),
    [
        ("{candidate}\0{oid}\0refs/heads/main\n", (), ValidationRejected),
        ("{candidate}\0malformed\0\n", (), GitCommandError),
        ("{candidate}\0{oid}\0\nextra\n", (), GitCommandError),
        ("foreign\0{oid}\0\n", (), GitCommandError),
        ("", ((0, b"refs/heads/gone\n", b""),), ValidationRejected),
        ("", ((1, b"", b""), (1, b"", b"")), None),
        ("{candidate}/child\0{oid}\0\n", ((1, b"", b""), (1, b"", b"")), None),
    ],
    ids=(
        "symbolic",
        "malformed-oid",
        "multiple-rows",
        "foreign-ref",
        "dangling",
        "missing",
        "child-ref-only",
    ),
)
def test_typed_fetch_refuses_uncertain_candidate_identity(
    git_process, reply, fallback, error
):
    from aitm_core.store.remote import ExactRemoteRef, GitRemoteAdapter

    repo, calls, respond = git_process
    candidate = "refs/aitm/candidates/planning-readback"
    respond(
        (0, b"", b""),
        (0, reply.format(candidate=candidate, oid=BEFORE).encode(), b""),
        *fallback,
    )
    endpoint = ExactRemoteRef("/fixture", PLANNING, BEFORE)
    if error:
        with pytest.raises(error):
            GitRemoteAdapter(repo).fetch_candidate(endpoint, candidate)
    else:
        assert not GitRemoteAdapter(repo).fetch_candidate(endpoint, candidate)
    observed = [argv[3:] for argv, _ in calls]
    assert observed[1] == candidate_listing(candidate)
    assert (
        observed[2:]
        == [
            ("symbolic-ref", "-q", candidate),
            ("rev-parse", "--verify", "--quiet", candidate),
        ][: len(fallback)]
    )


@pytest.mark.parametrize("push_status", [0, 1])
def test_adapter_publication_uses_readback_after_push(
    git_process, push_status, monkeypatch
):
    repo, calls, respond = git_process
    original = Snapshot(repo.identity, AFTER, "c" * 40)
    remote = Snapshot(repo.identity, BEFORE, "d" * 40)
    winner = Snapshot(repo.identity, "e" * 40, "f" * 40)
    installation = SimpleNamespace(
        repository=repo,
        store=StoreAnchor(
            store_uuid="fixture",
            planning_ref=PLANNING,
            planning_remote="origin",
            code_default_ref=DEFAULT,
            root_commit=BEFORE,
        ),
        policy_ref=lambda _: DEFAULT,
    )
    operation = Operation(
        operation_id="publish",
        owner=OperationOwner(actor=EventActor(kind="tool", harness="fixture")),
        policy_digest="a" * 64,
        category=OperationCategory.NORMAL,
        change=RelatedWriteSet(read_set=()),
        intent=FinalizationIntent(
            kind="test-fixture", version=1, related_preconditions=(), payload=b"{}"
        ),
    )
    local = OperationResult(
        CommandResult(
            operation_id=operation.operation_id, local=LocalOutcome.COMPLETED
        ),
        original,
    )
    shared = SimpleNamespace(status=ContinuityStatus.VERIFIED, valid_tip=BEFORE)
    prepared = SimpleNamespace(
        policy=SimpleNamespace(
            digest=operation.policy_digest,
            source=SimpleNamespace(digest=operation.policy_digest),
        ),
        outcome=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
        evidence=(),
        views=SimpleNamespace(
            shared=shared,
            code_freshness="fresh",
            local=SimpleNamespace(observed_commit=AFTER),
        ),
    )
    endpoint = "/fixture/shared"
    target = SimpleNamespace(
        _gate=lambda *_: nullcontext(lambda *_: None),
        transact=lambda *_: local,
    )
    monkeypatch.setattr(Publisher, "retain_request", lambda *_: None)
    monkeypatch.setattr(Publisher, "request", lambda *_: operation)
    monkeypatch.setattr(Publisher, "_committed_record", lambda *_: local)
    monkeypatch.setattr(
        Publisher,
        "record",
        lambda publisher, pin, request: local if pin == original else None,
    )
    monkeypatch.setattr(Repository, "tip", lambda self: original)
    monkeypatch.setattr(
        Repository,
        "read_tree",
        lambda self, revision: {
            BEFORE: remote,
            AFTER: original,
            winner.revision: winner,
        }[revision],
    )
    calls_before = len(calls)

    retained = []

    def preflight(*args, **kwargs):
        if len(calls) > calls_before:
            shared.valid_tip = winner.revision if push_status else AFTER
        return prepared

    def changed_read_set(publisher, locked, candidate, observed, policy):
        assert locked is target and candidate == original and observed == winner
        publisher._retain_ref(
            publisher._recovery_ref(candidate.revision), candidate.revision
        )
        raise ReplayConflict("read-set-changed at the observed winning snapshot")

    monkeypatch.setattr(Publisher, "_replay", changed_read_set)
    monkeypatch.setattr(
        Publisher, "_retain_ref", lambda _, ref, oid: retained.append((ref, oid))
    )

    monkeypatch.setattr(publication, "preflight_policy", preflight)
    monkeypatch.setattr(publication, "backend", lambda *args, **kwargs: target)
    porcelain = (
        b"!\trefs/heads/records:refs/heads/records\t[rejected] (stale info)\n"
        if push_status
        else b"Done\n"
    )
    replies = [
        (0, b"", b""),
        (0, b"", b""),
        (0, f"{endpoint}\n".encode(), b""),
        (push_status, porcelain, b"error: failed to push" if push_status else b""),
    ]
    if push_status:
        replies.append((1, b"", b""))
    respond(*replies)
    result = CommandService(installation, target).execute(operation, remote, prepared)
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.publication == (
        PublicationOutcome.PENDING if push_status else PublicationOutcome.VERIFIED
    )
    assert result.snapshot == original
    assert [argv[3] for argv, _ in calls] == [
        "merge-base",
        "merge-base",
        "remote",
        "push",
    ] + (["merge-base"] if push_status else [])
    assert calls[3][0][-3:] == ("--", endpoint, f"{AFTER}:{PLANNING}")
    if push_status:
        assert calls[4][0][3:] == (
            "merge-base",
            "--is-ancestor",
            winner.revision,
            AFTER,
        )
        assert any("read-set-changed" in detail for detail in result.command.evidence)
        assert retained == [(result.command.recovery, AFTER)]
    else:
        assert retained == []


def test_read_blob_requires_an_observed_object_id(git_process):
    repo, calls, _ = git_process

    with pytest.raises(ValueError, match="expected a full Git object identity"):
        repo.read_blob_object("refs/aitm/retained")
    assert not calls


@pytest.fixture
def identity_fixture(git_process):
    repo, calls, respond = git_process
    respond((0, b"", b""))
    install = installation(repo, BEFORE)
    assert [argv[3:] for argv, _ in calls] == [("check-ref-format", DEFAULT)]
    calls.clear()
    intent = plan_entry("adapter-probe", install.issuer)
    reservation = IdentityReservation(intent=intent, key=intent.source.semantic_key)
    claim = DispatchClaim(key=reservation.key, generation=1, token="exact-claim")
    result = IdentityResult(
        reservation=reservation,
        status="issued",
        issue=IssueRef(issuer=install.issuer, number=42),
        evidence=("provider-observation",),
    )
    return IdentityAuthority(install, Issuer(install.issuer)), claim, result


def blob_response(data):
    return f"{BEFORE} blob {len(data)}\n".encode() + data + b"\n"


def test_identity_adapter_reads_pinned_source_records(
    git_process, identity_fixture, monkeypatch
):
    repo, calls, respond = git_process
    list_scope = Mock(wraps=repo.scoped_tree_path_names)
    monkeypatch.setattr(
        Repository,
        "scoped_tree_path_names",
        lambda _, tree, scope: list_scope(tree, scope),
    )
    authority, claim, result = identity_fixture
    reservation = result.reservation
    root = f".aitm/identity/{reservation.key}"
    reserved_path = f"{root}/reservation.json"
    claim_path = f"{root}/claim-1.json"
    reserved = ReservationRecord(reservation=reservation).model_dump_json().encode()
    claim_body = claim.model_dump_json().encode()
    respond(
        (0, f"{claim_path}\0{reserved_path}\0".encode(), b""),
        (0, blob_response(claim_body) + blob_response(reserved), b""),
    )

    view = _View(Snapshot(repo.identity, BEFORE, AFTER), "a" * 64)
    state = authority._state(view, reservation.key)
    assert (
        state.reservation == reservation
        and state.claim == claim
        and state.issue is None
    )
    list_scope.assert_called_once_with(AFTER, root)
    assert [argv[3:] for argv, _ in calls] == [
        ("ls-tree", "-r", "--name-only", "-z", AFTER, root),
        ("cat-file", "--batch"),
    ]
    assert (
        calls[1][1]["input"]
        == f"{AFTER}:{claim_path}\n{AFTER}:{reserved_path}\n".encode()
    )


@pytest.mark.parametrize("failure", [None, "ancestry", "wrong-tree", "missing-tree"])
def test_identity_adapter_reads_pinned_source(
    git_process, identity_fixture, monkeypatch, failure
):
    repo, calls, respond = git_process
    authority, _, result = identity_fixture
    folder = ".aitm/drafts/2026-11/adapter-draft"
    entity = EntityRef(identity="adapter-draft", document=f"{folder}/draft.md")
    body = b'---\n{"schema":"aitm.intake/v1","identity":"adapter-draft"}\n---\nDraft body\n'
    source_tree, head_tree, expected_folder = "c" * 40, "d" * 40, "e" * 40
    original = Snapshot(repo.identity, BEFORE, source_tree)
    current = Snapshot(repo.identity, AFTER, head_tree)

    def read_original(_repo, revision):
        assert revision == BEFORE
        return original

    monkeypatch.setattr(Repository, "read_tree", read_original)
    intent = result.reservation.intent.model_copy(
        update={
            "source": DraftSource(
                entity=entity,
                snapshot=SourceSnapshot(commit=BEFORE, tree=source_tree),
                draft_tree=expected_folder,
                document_digest=sha256(body).hexdigest(),
            )
        }
    )
    response = [
        (0, b"", b""),
        (1 if failure == "ancestry" else 0, b"", b""),
        (0, blob_response(body), b""),
        (0, expected_folder.encode() + b"\n", b""),
        (0, blob_response(body), b""),
        (
            1 if failure == "missing-tree" else 0,
            b""
            if failure == "missing-tree"
            else (
                (BEFORE if failure == "wrong-tree" else expected_folder) + "\n"
            ).encode(),
            b"",
        ),
    ]
    respond(*response)
    view = _View(current, "a" * 64)
    if failure:
        reason = (
            "outside the planning history" if failure == "ancestry" else "frozen source"
        )
        with pytest.raises(IdentityConflict, match=reason):
            authority._check_source(view, intent)
    else:
        authority._check_source(view, intent)
    expected = [
        ("check-ref-format", DEFAULT),
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
        ("cat-file", "--batch"),
        ("rev-parse", "--verify", f"{source_tree}:{folder}"),
        ("cat-file", "--batch"),
        ("rev-parse", "--verify", f"{head_tree}:{folder}"),
    ]
    assert [argv[3:] for argv, _ in calls] == (
        expected[:2] if failure == "ancestry" else expected
    )
    if failure != "ancestry":
        assert [calls[i][1]["input"] for i in (2, 4)] == [
            f"{tree}:{entity.document}\n".encode() for tree in (source_tree, head_tree)
        ]


@pytest.mark.parametrize(
    "reply",
    [
        "create",
        "same-winner",
        "other-issue",
        "other-claim",
        "other-reservation",
        "missing-cas",
        "malformed",
        "read-error",
        "blob-error",
    ],
)
def test_identity_adapter_retains_exact_observation(
    git_process, identity_fixture, monkeypatch, reply
):
    repo, calls, respond = git_process
    authority, claim, result = identity_fixture
    resolve_ref = Mock(wraps=repo.resolve_retained_ref)
    read_object = Mock(wraps=repo.read_blob_object)
    monkeypatch.setattr(
        Repository,
        "resolve_retained_ref",
        lambda _, ref: resolve_ref(ref),
    )
    monkeypatch.setattr(Repository, "read_blob_object", lambda _, oid: read_object(oid))
    select_blob = Mock(wraps=repo.write_blob)
    monkeypatch.setattr(Repository, "write_blob", lambda _, data: select_blob(data))
    reservation = result.reservation
    expected = IssuedRecord(claim=claim.token, result=result)
    raw = expected.model_dump_json().encode()
    digest = sha256(
        f"fixture-store\0{reservation.key}\0exact-claim".encode()
    ).hexdigest()
    ref = f"refs/aitm/issuer-observations/{digest}"
    observed = []
    view = _View(Snapshot(repo.identity, BEFORE, AFTER), "a" * 64)

    def record_write(_view, path, record, _identity, pins, *, ownership):
        assert (_view, path, record) == (
            view,
            f".aitm/identity/{reservation.key}/issue.json",
            expected,
        )
        root = f".aitm/identity/{reservation.key}"
        assert pins == (
            f"{root}/reservation.json",
            f"{root}/claim-1.json",
            f"{root}/claim-2.json",
        )
        assert ownership == IssueOwner(issue=result.issue, key=reservation.key)
        observed.append(record)
        return True

    # Isolate the observation ref protocol. The workflow cases exercise these
    # planning reads, ownership checks and atomic publication together.
    monkeypatch.setattr(authority, "_view", lambda _intent: view)
    monkeypatch.setattr(
        authority,
        "_state",
        lambda *_: _State(reservation, claim, observed[0] if observed else None),
    )
    monkeypatch.setattr(authority, "_issue_owner", lambda *_: None)
    monkeypatch.setattr(authority, "_write", record_write)
    want = [("rev-parse", "--verify", "--quiet", ref)]
    if reply == "read-error":
        respond((128, b"", b"read failure"))
        with pytest.raises(GitCommandError, match="rev-parse.*read failure"):
            authority._retain_issue(result, claim)
    elif reply == "blob-error":
        want.append(("cat-file", "blob", BEFORE))
        respond((0, f"{BEFORE}\n".encode(), b""), (128, b"", b"not a blob"))
        with pytest.raises(GitCommandError, match="cat-file.*not a blob"):
            authority._retain_issue(result, claim)
    else:
        create = reply == "create"
        replies = [
            (1, b"", b""),
            (0, f"{AFTER}\n".encode(), b""),
            (0 if create else 128, b"", b"CAS refused"),
        ]
        want += [
            ("hash-object", "-w", "--stdin"),
            ("update-ref", "--no-deref", ref, AFTER, "0" * 40),
        ]
        if not create:
            want.append(("rev-parse", "--verify", "--quiet", ref))
            if reply == "missing-cas":
                replies.append((1, b"", b""))
            else:
                winner = expected
                if reply == "other-issue":
                    winner = expected.model_copy(
                        update={
                            "result": result.model_copy(
                                update={
                                    "issue": IssueRef(
                                        issuer=authority.provider.issuer, number=43
                                    )
                                }
                            )
                        }
                    )
                elif reply == "other-claim":
                    winner = expected.model_copy(update={"claim": "different-claim"})
                elif reply == "other-reservation":
                    other_intent = plan_entry(
                        "other-request", authority.provider.issuer, key="other-key"
                    )
                    other = IdentityReservation(
                        intent=other_intent, key=other_intent.source.semantic_key
                    )
                    winner = expected.model_copy(
                        update={
                            "result": result.model_copy(update={"reservation": other})
                        }
                    )
                want.append(("cat-file", "blob", BEFORE))
                replies += [
                    (0, f"{BEFORE}\n".encode(), b""),
                    (
                        0,
                        b"malformed"
                        if reply == "malformed"
                        else winner.model_dump_json().encode(),
                        b"",
                    ),
                ]
        respond(*replies)
        errors = {
            "other-issue": (IdentityConflict, "conflicting permanent identities"),
            "other-claim": (IdentityConflict, "disagrees with the retained claim"),
            "other-reservation": (
                IdentityConflict,
                "disagrees with the retained claim",
            ),
            "missing-cas": (GitCommandError, "update-ref.*CAS refused"),
            "malformed": (ValidationError, "Invalid JSON"),
        }
        if reply in errors:
            error, message = errors[reply]
            with pytest.raises(error, match=message):
                authority._retain_issue(result, claim)
        else:
            assert authority._retain_issue(result, claim) == result
        assert calls[1][1]["input"] == raw
    assert [argv[3:] for argv, _ in calls] == want
    assert resolve_ref.call_args_list == [
        call(argv[-1]) for argv in want if argv[0] == "rev-parse"
    ]
    assert read_object.call_args_list == [
        call(argv[-1]) for argv in want if argv[0] == "cat-file"
    ]
    assert observed == ([expected] if reply in {"create", "same-winner"} else [])
    if reply in {"read-error", "blob-error"}:
        select_blob.assert_not_called()
    else:
        select_blob.assert_called_once_with(raw)


@pytest.mark.parametrize(
    "scenario",
    [
        "create",
        "same-winner",
        "different-winner",
        "missing-winner",
        "wrong-operation",
        "ref-error",
        "blob-error",
    ],
)
def test_c21_local_intent_exact_retention_protocol(git_process, monkeypatch, scenario):
    repo, calls, respond = git_process
    resolve_ref = Mock(wraps=repo.resolve_retained_ref)
    read_object = Mock(wraps=repo.read_blob_object)
    monkeypatch.setattr(
        Repository,
        "resolve_retained_ref",
        lambda _, ref: resolve_ref(ref),
    )
    monkeypatch.setattr(Repository, "read_blob_object", lambda _, oid: read_object(oid))
    select_blob = Mock(wraps=repo.write_blob)
    monkeypatch.setattr(Repository, "write_blob", lambda _, data: select_blob(data))
    respond((0, b"", b""))
    anchor = installation(repo, BEFORE)
    assert [argv[3:] for argv, _ in calls] == [("check-ref-format", DEFAULT)]
    calls.clear()
    backlog = LocalBacklog(
        GraduationService(anchor, OperationOwner(actor=EventActor(kind="tool")))
    )
    intent = plan_entry("local-request", anchor.issuer).model_copy(
        update={"shared": False}
    )
    raw = intent.model_dump_json().encode()
    digest = sha256(b"fixture-store\0local-request").hexdigest()
    ref = f"refs/aitm/local-graduation-intents/{digest}"
    expected = [("rev-parse", "--verify", "--quiet", ref)]
    if scenario == "ref-error":
        respond((128, b"", b"cannot read ref"))
        with pytest.raises(GraduationConflict, match="Cannot verify"):
            backlog._retain_intent(intent)
    elif scenario == "blob-error":
        expected.append(("cat-file", "blob", BEFORE))
        respond((0, f"{BEFORE}\n".encode(), b""), (128, b"", b"not a blob"))
        with pytest.raises(GitCommandError, match="cat-file.*not a blob"):
            backlog._retain_intent(intent)
    else:
        replies = [
            (1, b"", b""),
            (0, f"{AFTER}\n".encode(), b""),
            (0 if scenario == "create" else 128, b"", b"CAS rejected"),
        ]
        expected += [
            ("hash-object", "-w", "--stdin"),
            ("update-ref", "--no-deref", ref, AFTER, "0" * 40),
        ]
        if scenario != "create":
            expected.append(expected[0])
            if scenario == "missing-winner":
                replies.append((1, b"", b""))
            else:
                winner = intent
                if scenario == "different-winner":
                    winner = intent.model_copy(update={"kind": "epic"})
                elif scenario == "wrong-operation":
                    winner = intent.model_copy(update={"operation_id": "foreign"})
                replies.extend(
                    (
                        (0, f"{BEFORE}\n".encode(), b""),
                        (0, winner.model_dump_json().encode(), b""),
                    )
                )
                expected.append(("cat-file", "blob", BEFORE))
        respond(*replies)
        if scenario in {"different-winner", "missing-winner", "wrong-operation"}:
            why = (
                "operation identity does not match"
                if scenario == "wrong-operation"
                else "Cannot retain the exact"
            )
            with pytest.raises(GraduationConflict, match=why):
                backlog._retain_intent(intent)
        else:
            assert backlog._retain_intent(intent) is None
        assert calls[1][1]["input"] == raw
    assert [argv[3:] for argv, _ in calls] == expected
    assert resolve_ref.call_args_list == [
        call(argv[-1]) for argv in expected if argv[0] == "rev-parse"
    ]
    assert read_object.call_args_list == [
        call(argv[-1]) for argv in expected if argv[0] == "cat-file"
    ]
    if scenario in {"ref-error", "blob-error"}:
        select_blob.assert_not_called()
    else:
        select_blob.assert_called_once_with(raw)
