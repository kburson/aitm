"""Cover Python's Git process contract with controlled subprocess replies."""

from contextlib import nullcontext
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
    StoreAnchor,
)
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    RelatedWriteSet,
)
from aitm_core.services import CommandService
from aitm_core.store import fetch, objects, publication
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import _direct_ref
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree
from aitm_core.store.publication import Publisher, ReplayConflict
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.memory_refs import MemoryRefs

BEFORE = "a" * 40
AFTER = "b" * 40


@pytest.fixture
def git_process(tmp_path, monkeypatch):
    calls = []
    replies = iter(((0, b"", b""), (0, b"/fixture/git\n", b""), (0, b"sha1\n", b"")))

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


def test_git_error_keeps_the_command_and_decoded_stderr(git_process):
    repo, _, respond = git_process
    respond((128, b"", b" bad object \xff\n"))

    with pytest.raises(GitCommandError, match="git cat-file failed: bad object �"):
        repo._git("cat-file", "-t", AFTER)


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


def publisher_for(repo):
    store = SimpleNamespace(store_uuid="fixture", planning_remote="origin")
    return Publisher(SimpleNamespace(repository=repo, store=store))


def test_publisher_uses_a_literal_remote_endpoint_and_exact_lease(git_process):
    repo, calls, respond = git_process
    publisher = publisher_for(repo)
    endpoint = "/fixture/remote with spaces\nand-newline"
    respond((0, b"", b""), (0, (endpoint + "\n").encode(), b""), (1, b"", b"stale"))

    publisher._push(AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("merge-base", "--is-ancestor", BEFORE, AFTER),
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
    replies = [(0, b"", b""), (0, b"", b""), (0, f"{endpoint}\n".encode(), b"")]
    if not status:
        replies.extend(
            (
                (0, f"{BEFORE}\t{PLANNING}\n".encode(), b""),
                (0, b"", b""),
                (1, b"", b""),
                (0, BEFORE.encode() + b"\n", b""),
            )
        )
    else:
        replies.append(
            (status, b"", b"fatal: repository is unavailable" if status == 128 else b"")
        )
    respond(*replies)
    result = fetch._fetch(repo, "origin", PLANNING, "planning")
    argv = [call[0][3:] for call in calls]
    assert argv[:4] == [
        ("check-ref-format", "refs/remotes/origin/HEAD"),
        ("check-ref-format", PLANNING),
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
        assert argv[4][-3:] == ("--", endpoint, f"+{PLANNING}:{candidate}")
        assert argv[-2:] == [
            ("symbolic-ref", "-q", candidate),
            ("rev-parse", "--verify", "--quiet", candidate),
        ]
    assert len(argv) == (7 if not status else 4)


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
