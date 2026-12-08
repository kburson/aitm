import hashlib
import json
import os
import shutil
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from threading import Barrier
from uuid import UUID

import pytest
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from publication_git_fixture import config_process
from publication_git_fixture import publication_git as publication_git

from aitm_usage.effort import session_publication as publication
from aitm_usage.effort.receipts import Outcome, Role, TimeBasis, UsageScope
from aitm_usage.effort.session import PublicReceipt
from aitm_usage.effort.session_publication import PublicationEntry, publish_receipts
from aitm_usage.types import Availability, TokenCounts, _encode

PROJECT = UUID("526d9fbd-6e2d-4535-8dd1-2a5daa6d60e7")
STORY = ".aitm/stories/004/457"
PLANNING = "refs/heads/planning"
ORIGIN_CONFIG = ("config", "--null", "--includes", "--get-regexp", r"^(remote|url)\.")


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


@pytest.fixture
def repo_pair(publication_git):
    git = publication_git
    checkout = git.checkout("checkout")
    for story in (457, 458):
        path = checkout.root / f".aitm/stories/004/{story}"
        path.mkdir(parents=True)
        (path / "story.md").write_text(f'---\nid: {story}\ntitle: "test"\n---\n')
    git.commit(checkout, "planning fixture")
    git.push(checkout)
    return checkout, git


def receipt(identity="a" * 64, *, revision=1, story=457, marker="one", previous=None):
    payload = PublicReceipt(
        schema="aitm.session-turn/v1",
        project=PROJECT,
        story=story,
        identity=identity,
        revision=revision,
        attempt="5" * 64,
        role=Role.WORKER,
        provider="codex",
        version="0.171.0-alpha.13.2",
        surface="desktop",
        observed_at=datetime(2026, 11, 25, tzinfo=UTC),
        started_at=None,
        ended_at=None,
        time_basis=TimeBasis.UNKNOWN,
        coverage=Availability.UNKNOWN,
        outcome=Outcome.UNKNOWN,
        usage_scope=UsageScope.BOUNDED,
        tokens=TokenCounts(),
        evidence_sha256=hashlib.sha256(marker.encode()).hexdigest(),
        previous_receipt_sha256=previous,
        model=None,
        rate_inputs=None,
        reported_grok_usd_ticks=None,
        grok_cache_creation_tokens=None,
    )
    return PublicationEntry(
        story, identity, revision, _encode(payload, PublicReceipt).encode()
    )


@pytest.mark.parametrize(
    "remote",
    [
        "/fixture/planning repo.git",
        "file:///fixture/planning%20repo.git",
        "https://example.invalid/planning.git",
        "ssh://git@example.invalid/planning.git",
    ],
    ids=["file", "file-uri", "https", "ssh"],
)
def test_receipt_adapter_uses_literal_remote_with_exact_lease(
    tmp_path, monkeypatch, remote
):
    checkout = tmp_path / "checkout"
    executable = tmp_path / "alternate git"
    tip = "a" * 40
    candidate = "b" * 40
    fetch_ref = "refs/aitm/session-publication/fixture"
    fetch = (
        "fetch",
        "--no-tags",
        "--no-write-fetch-head",
        "--no-auto-maintenance",
        "--no-recurse-submodules",
        "--refmap=",
        "--",
        remote,
        f"{PLANNING}:{fetch_ref}",
    )
    push = (
        "push",
        "--porcelain",
        "--no-follow-tags",
        "--no-recurse-submodules",
        f"--force-with-lease={PLANNING}:{tip}",
        "--",
        remote,
        f"{candidate}:{PLANNING}",
    )
    origin = ("remote", "get-url", "--all", "origin")
    push_origin = ("remote", "get-url", "--push", "--all", "origin")
    resolve = ("rev-parse", "--verify", f"{fetch_ref}^{{commit}}")
    rewrites = (
        "config",
        "--null",
        "--get-regexp",
        r"^url\..*\.(insteadof|pushinsteadof)$",
    )
    inspection = (
        [(ORIGIN_CONFIG, 0, b"remote.origin.url\n" + remote.encode() + b"\0")]
        if remote.startswith("/")
        else [
            (origin, 0, remote.encode() + b"\n"),
            (push_origin, 0, remote.encode() + b"\n"),
            (rewrites, 1, b""),
        ]
    )
    commands = iter(
        [
            *inspection,
            (fetch, 0, b""),
            (resolve, 0, tip.encode() + b"\n"),
            *inspection,
            (push, 1, b""),
            *inspection,
            (fetch, 0, b""),
            (resolve, 0, candidate.encode() + b"\n"),
        ]
    )
    monkeypatch.setenv("GIT_DIR", "/foreign")
    monkeypatch.setenv("GIT_INDEX_FILE", "/foreign/index")

    def run(command, *, env, input, capture_output, timeout):
        expected, status, stdout = next(commands)
        assert command == [str(executable), "-C", str(checkout), *expected]
        assert input is None and capture_output and timeout > 0
        assert env["GIT_NO_REPLACE_OBJECTS"] == "1"
        assert env["GIT_TERMINAL_PROMPT"] == "0"
        transport = expected[0] in {"fetch", "push"}
        assert env["GIT_ALLOW_PROTOCOL"] == ("file:https:ssh" if transport else "")
        if not transport:
            assert env["GIT_NO_LAZY_FETCH"] == "1"
        assert "GIT_DIR" not in env and "GIT_INDEX_FILE" not in env
        return subprocess.CompletedProcess(command, status, stdout, b"private stderr")

    def start(command, *, env, **kwargs):
        return config_process(
            run(command, env=env, input=None, capture_output=True, timeout=1)
        )

    git = publication.GitReceiptPublisher(
        checkout, git_executable=executable, run=run, start_process=start
    )
    assert git.fetch_tip(remote, fetch_ref) == tip
    git.push(remote, publication._StagedReceiptCommit(candidate, tip))
    assert git.fetch_tip(remote, fetch_ref) == candidate
    assert next(commands, None) is None


@pytest.mark.parametrize(
    ("snapshot", "resolved_push", "rewrite", "error"),
    [
        pytest.param(
            b"remote.origin.pushurl\n/approved repo.git\0{url}",
            b"",
            b"",
            None,
            id="identical-push-first",
        ),
        pytest.param(
            b"{url}{url}",
            b"/approved repo.git\n/approved repo.git\n",
            b"",
            "does not match origin",
            id="duplicate-route",
        ),
        pytest.param(
            b"{url}remote.origin.pushurl\n/different.git\0",
            b"/different.git\n",
            b"",
            "does not match origin",
            id="different-push",
        ),
        pytest.param(
            b"{url}url./different.git.insteadof\n/approved repo.git\0",
            b"/approved repo.git\n",
            b"url./different.git.insteadof\n/approved repo.git\0",
            "rewrite",
            id="applicable-rewrite",
        ),
        pytest.param(
            b"{url}url./different.git.insteadof\n/other\0",
            b"/approved repo.git\n",
            b"url./different.git.insteadof\n/other\0",
            None,
            id="nonapplicable-rewrite-falls-back",
        ),
        pytest.param(
            b"{url}remote.other.url\nhttps://example.invalid/elsewhere.git\0",
            b"/approved repo.git\n",
            b"",
            None,
            id="configured-network-falls-back",
        ),
        pytest.param(
            b"{url}remote.origin.pushurl\n/approved repo.git",
            b"/approved repo.git\n",
            b"",
            None,
            id="truncated-snapshot-falls-back",
        ),
        pytest.param(
            None, b"/approved repo.git\n", b"", None, id="failed-snapshot-falls-back"
        ),
    ],
)
def test_local_origin_shortcut_requires_a_complete_unambiguous_snapshot(
    tmp_path, snapshot, resolved_push, rewrite, error
):
    remote = "/approved repo.git"
    replies = (
        [(ORIGIN_CONFIG, 2, b"")]
        if snapshot is None
        else [
            (
                ORIGIN_CONFIG,
                0,
                snapshot.replace(b"{url}", b"remote.origin.url\n/approved repo.git\0"),
            )
        ]
    )
    if resolved_push:
        replies.extend(
            [
                (("remote", "get-url", "--all", "origin"), 0, remote.encode() + b"\n"),
                (("remote", "get-url", "--push", "--all", "origin"), 0, resolved_push),
            ]
        )
        if not error or error == "rewrite":
            replies.append(
                (
                    (
                        "config",
                        "--null",
                        "--get-regexp",
                        r"^url\..*\.(insteadof|pushinsteadof)$",
                    ),
                    0 if rewrite else 1,
                    rewrite,
                )
            )

    def run(command, *, env, **kwargs):
        args, code, output = replies.pop(0)
        assert tuple(command[3:]) == args
        assert env["GIT_ALLOW_PROTOCOL"] == ""
        return subprocess.CompletedProcess(command, code, output, b"")

    def start(command, *, env, **kwargs):
        return config_process(run(command, env=env, **kwargs))

    adapter = publication.GitReceiptPublisher(tmp_path, run=run, start_process=start)
    if error:
        with pytest.raises(publication.PublicationHold, match=error):
            adapter.require_origin(remote)
    else:
        adapter.require_origin(remote)
    assert not replies


def test_receipt_adapter_refuses_rewriting_approved_literal(tmp_path):
    remote = "https://example.invalid/planning.git"
    commands = []

    def run(command, *, env, input, capture_output, timeout):
        args = command[3:]
        commands.append(args[0])
        if args[0] == "remote":
            return subprocess.CompletedProcess(command, 0, remote.encode() + b"\n", b"")
        if args[0] == "config":
            return subprocess.CompletedProcess(
                command,
                0,
                b"url.ssh://unexpected.invalid/.pushinsteadof\nhttps://example.invalid/\0",
                b"",
            )
        pytest.fail("Git attempted transport for a rewritten endpoint")

    adapter = publication.GitReceiptPublisher(tmp_path, run=run)
    with pytest.raises(publication.PublicationHold, match="rewrite"):
        adapter.push(remote, publication._StagedReceiptCommit("a" * 40, "b" * 40))
    assert commands == ["remote", "remote", "config"]


@pytest.mark.parametrize("failure", ["overflow", "read-error", "timeout"])
def test_local_origin_capture_stops_at_the_expected_record_bound(
    tmp_path, monkeypatch, failure
):
    remote = "/approved repo.git"
    endpoint = remote.encode() + b"\0"
    bound = len(b"remote.origin.url\n" + b"remote.origin.pushurl\n" + endpoint * 2)
    large = b"remote.other.url\n/" + b"x" * 131072 + b"\0"
    commands = []

    if failure == "read-error":

        def fail_read(*args):
            raise OSError("pipe read failed")

        monkeypatch.setattr(publication.os, "read", fail_read)
    if failure == "timeout":
        monkeypatch.setattr(publication, "select", lambda *args: ([], [], []))

    @contextmanager
    def start(command, **kwargs):
        assert tuple(command[3:]) == ORIGIN_CONFIG
        assert kwargs["bufsize"] == 0
        result = subprocess.CompletedProcess(command, 0, large, b"")
        with config_process(result) as child:
            yield child
            assert child.stdout.tell() == (bound + 1 if failure == "overflow" else 0)
            assert child.returncode == -9

    def run(command, **kwargs):
        args = tuple(command[3:])
        commands.append(args[0])
        assert args != ORIGIN_CONFIG
        return subprocess.CompletedProcess(
            command,
            int(args[0] == "config"),
            remote.encode() + b"\n" if args[0] == "remote" else b"",
            b"",
        )

    adapter = publication.GitReceiptPublisher(tmp_path, run=run, start_process=start)
    adapter.require_origin(remote)
    assert commands == ["remote", "remote", "config"]


def test_native_receipt_git_leased_file_push(tmp_path):
    search_path = "/usr/bin" if sys.platform == "darwin" else None
    git = shutil.which("git", path=search_path)
    assert git is not None
    executable = Path(git).absolute()
    remote = tmp_path / "approved planning.git"
    repository = tmp_path / "checkout"
    local = repository / ".git"
    for metadata in (local, remote):
        (metadata / "objects").mkdir(parents=True)
        (metadata / "refs" / "heads").mkdir(parents=True)
        (metadata / "HEAD").write_text("ref: refs/heads/planning\n", encoding="ascii")
    (local / "config").write_text(
        f"[core]\nrepositoryformatversion = 0\nbare = false\n"
        f'[remote "origin"]\nurl = "{remote.as_posix()}"\n'
        "[push]\nfollowTags = true\n",
        encoding="utf-8",
    )
    (remote / "config").write_bytes(
        b"[core]\nrepositoryformatversion = 0\nbare = true\n"
        b"[receive]\nautogc = false\nunpacklimit = 100\n"
    )

    def seed(kind, body, targets=(local, remote)):
        content = kind + b" " + str(len(body)).encode() + b"\0" + body
        oid = hashlib.sha1(content).hexdigest()
        for metadata in targets:
            directory = metadata / "objects" / oid[:2]
            directory.mkdir(exist_ok=True)
            (directory / oid[2:]).write_bytes(zlib.compress(content))
        return oid

    empty_tree = seed(b"tree", b"")
    actor = b"Fixture <test@example.invalid> 1795622400 +0000"
    identity = b"author " + actor + b"\ncommitter " + actor + b"\n\nfixture\n"
    parent = seed(b"commit", b"tree " + empty_tree.encode() + b"\n" + identity)
    data = receipt().data
    blob = seed(b"blob", data, (local,))
    tree = seed(b"tree", b"100644 receipt.json\0" + bytes.fromhex(blob), (local,))
    candidate = seed(
        b"commit",
        b"tree " + tree.encode() + b"\nparent " + parent.encode() + b"\n" + identity,
        (local,),
    )
    tag_ref = "refs/tags/ambient"
    tag = seed(
        b"tag",
        f"object {candidate}\ntype commit\ntag ambient\ntagger ".encode()
        + actor
        + b"\n\nnot an authorized destination\n",
        (local,),
    )
    (local / tag_ref).parent.mkdir()
    (local / tag_ref).write_bytes(tag.encode() + b"\n")
    remote_ref = remote / PLANNING
    remote_ref.write_bytes(parent.encode() + b"\n")
    index = local / "index"
    index.write_bytes(b"caller index sentinel")
    trace = tmp_path / "git-trace.jsonl"

    def traced_env(env):
        return env | {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ALLOW_PROTOCOL": "file" if env["GIT_ALLOW_PROTOCOL"] else "",
            "GIT_TRACE2_EVENT": str(trace),
        }

    def run(command, *, env, **kwargs):
        return subprocess.run(command, env=traced_env(env), **kwargs)

    def start(command, *, env, **kwargs):
        return subprocess.Popen(command, env=traced_env(env), **kwargs)

    adapter = publication.GitReceiptPublisher(
        repository, git_executable=executable, run=run, start_process=start
    )
    adapter.push(str(remote), publication._StagedReceiptCommit(candidate, parent))
    assert remote_ref.read_bytes() == candidate.encode() + b"\n"
    assert not (remote / tag_ref).exists()
    published = remote / "objects" / blob[:2] / blob[2:]
    assert zlib.decompress(published.read_bytes()).split(b"\0", 1)[1] == data
    assert not (local / PLANNING).exists()
    assert index.read_bytes() == b"caller index sentinel"
    events = [json.loads(line) for line in trace.read_bytes().splitlines()]
    starts = [event for event in events if event["event"] == "start"]
    assert 3 < len(starts) < 10
    assert tuple(starts[0]["argv"][3:]) == ORIGIN_CONFIG
    assert starts[1]["argv"][3] == "push"
    assert any("receive-pack" in event["argv"][0] for event in starts)


def test_publishes_once_without_touching_worktree(repo_pair):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    (checkout / STORY / "story.md").write_text("uncommitted local edit\n")
    before = work.caller_state()
    item = receipt()
    tip = publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip
    assert git.read(tip, item.path) == item.data
    assert publish_receipts(checkout, str(remote), PROJECT, [item]) == tip
    assert work.caller_state() == before
    assert work.branch == "work"
    assert not work.refs

    second = receipt(revision=2, previous=hashlib.sha256(item.data).hexdigest())
    tip = publish_receipts(checkout, str(remote), PROJECT, [second])
    for landed in (item, second):
        assert git.read(tip, landed.path) == landed.data

    with pytest.raises(ValueError, match="conflicting immutable"):
        publish_receipts(
            checkout,
            str(remote),
            PROJECT,
            [receipt("b" * 64), receipt(marker="conflict")],
        )
    assert git.tip == tip

    work.push_url = str(remote.parent / "other.git")
    with pytest.raises(ValueError, match="remote"):
        publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip


def test_conflict_does_not_push_new_files_in_same_batch(planning_tree):
    first = receipt()
    planning_tree.write(first.path, first.data)
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    with pytest.raises(ValueError, match="conflicting immutable"):
        tree.missing(
            publication._validated_batch(
                PROJECT, [receipt("b" * 64), receipt(marker="conflict")]
            )
        )


def test_refuses_mismatched_identity_project_and_remote(monkeypatch):
    from unittest.mock import Mock, call

    item = receipt()
    wrong_fields = PublicationEntry(457, "b" * 64, 1, item.data)
    repo = Path("/fixture/checkout")
    remote = "https://example.invalid/approved/planning.git"
    read = Mock(side_effect=[remote.encode() + b"\n", b"other.git\n"])
    adapter = publication.GitReceiptPublisher(repo)
    monkeypatch.setattr(adapter, "_read", read)
    with pytest.raises(ValueError, match="scope"):
        publication._validated_batch(PROJECT, [wrong_fields])
    with pytest.raises(ValueError, match="scope"):
        publication._validated_batch(UUID(int=1), [item])
    read.assert_not_called()
    with pytest.raises(ValueError, match="remote"):
        adapter.require_origin(remote)
    assert read.call_args_list == [
        call("remote", "get-url", "--all", "origin"),
        call("remote", "get-url", "--push", "--all", "origin"),
    ]


def test_refuses_missing_story_and_symlinked_tree(repo_pair):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    with pytest.raises(ValueError, match="story"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt(story=459)])
    tip = git.commit(
        work, "conflicting entry type", symlink=(f"{STORY}/attachments", "elsewhere")
    )
    git.push(work)
    with pytest.raises(ValueError, match="tree"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt()])
    assert git.tip == tip


def test_recovers_remote_acceptance_after_lost_push_ack(repo_pair, monkeypatch):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    real_run = publication.GitReceiptPublisher._run

    def lose_ack(repo, *args, **kwargs):
        result = real_run(repo, *args, **kwargs)
        if args[0] == "push" and result.returncode == 0:
            return subprocess.CompletedProcess(result.args, 1, b"", b"lost ack")
        return result

    monkeypatch.setattr(publication.GitReceiptPublisher, "_run", lose_ack)
    item = receipt()
    tip = publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip
    assert git.read(tip, item.path) == item.data

    # Verify the publisher rereads the unchanged tip after every refusal.
    pushes = []

    def refuse(repo, *args, **kwargs):
        if args[0] == "push":
            pushes.append(args)
            return subprocess.CompletedProcess(args, 1, b"", b"policy refused")
        return real_run(repo, *args, **kwargs)

    monkeypatch.setattr(publication.GitReceiptPublisher, "_run", refuse)
    with pytest.raises(publication.PublicationHold, match="unverified"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt("b" * 64)])
    assert len(pushes) == 3
    assert git.tip == tip


def test_concurrent_writers_keep_both_disjoint_receipts(repo_pair, monkeypatch):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    first_push = Barrier(2, timeout=15)
    real_run = publication.GitReceiptPublisher._run
    tries = set()

    def overlap_pushes(repo, *args, **kwargs):
        if args[0] == "push" and args[-1] not in tries and len(tries) < 2:
            tries.add(args[-1])
            first_push.wait()
        return real_run(repo, *args, **kwargs)

    monkeypatch.setattr(publication.GitReceiptPublisher, "_run", overlap_pushes)
    items = [receipt(), receipt("b" * 64)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        sends = [
            pool.submit(publish_receipts, checkout, str(remote), PROJECT, [item])
            for item in items
        ]
        for future in sends:
            future.result()
    tip = git.tip
    for item in items:
        assert git.read(tip, item.path) == item.data


@pytest.fixture
def planning_tree(pinned_evidence, monkeypatch):
    from types import SimpleNamespace

    evidence = pinned_evidence(STORY, 457)

    def read(adapter, *args):
        return evidence.response(
            SimpleNamespace(
                repository=adapter.repository, commit=next(reversed(evidence.commits))
            ),
            *args,
            limit=2 * 1024 * 1024,
        )

    monkeypatch.setattr(publication.GitReceiptPublisher, "_read", read)
    return evidence


def test_observation_cannot_move_to_another_story_in_later_revision(planning_tree):
    first = receipt()
    planning_tree.write(first.path, first.data)
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    predecessor = hashlib.sha256(first.data).hexdigest()
    moved = receipt(story=458, revision=2, previous=predecessor)
    with pytest.raises(ValueError, match="another story"):
        tree.missing(publication._validated_batch(PROJECT, [moved]))


def test_revision_requires_its_exact_public_predecessor(planning_tree):
    first = receipt()
    second = receipt(revision=2, previous=hashlib.sha256(first.data).hexdigest())
    wrong_root = receipt(marker="wrong")
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    with pytest.raises(ValueError, match="predecessor"):
        tree.missing(publication._validated_batch(PROJECT, [second]))
    with pytest.raises(ValueError, match="predecessor"):
        tree.missing(publication._validated_batch(PROJECT, [wrong_root, second]))
    assert tree.missing(publication._validated_batch(PROJECT, [second, first])) == [
        second,
        first,
    ]


def test_policy_refusal_retains_remote_and_bounds_pushes(planning_tree, monkeypatch):
    from contextlib import nullcontext

    tip = planning_tree.pin()
    item = receipt()
    remote = "https://example.invalid/approved/planning.git"
    fetches = []
    pushes = []
    cleanup = []
    real_read = publication.GitReceiptPublisher._read

    def read(adapter, *args, **kwargs):
        if args[0] == "remote":
            assert args in {
                ("remote", "get-url", "--all", "origin"),
                ("remote", "get-url", "--push", "--all", "origin"),
            }
            return remote.encode() + b"\n"
        if args[0] == "rev-parse":
            assert args == ("rev-parse", "--verify", f"{fetches[-1]}^{{commit}}")
            return tip.encode() + b"\n"
        return real_read(adapter, *args)

    def git_transport(adapter, *args, **kwargs):
        assert adapter.repository is planning_tree
        match args[0]:
            case "config":
                return subprocess.CompletedProcess(args, 1, b"", b"")
            case "fetch":
                assert args[-2] == remote
                source, destination = args[-1].split(":")
                assert source == PLANNING
                fetches.append(destination)
                return subprocess.CompletedProcess(args, 0, b"", b"")
            case "push":
                assert args[-2] == remote
                assert f"--force-with-lease={PLANNING}:{tip}" in args
                pushes.append(args[-1])
                return subprocess.CompletedProcess(args, 1, b"", b"policy refused")
            case "update-ref":
                assert args[1] == "-d"
                cleanup.append(args[-1])
                return subprocess.CompletedProcess(args, 0, b"", b"")
            case _:
                pytest.fail(f"Unexpected Git transport operation: {args!r}")

    def candidate(adapter, index, base, files):
        assert (adapter.repository, index, base, files) == (
            planning_tree,
            Path("/fixture/stage/index"),
            tip,
            {item.path: item.data},
        )
        return publication._StagedReceiptCommit("c" * 40, tip)

    monkeypatch.setattr(
        publication.tempfile,
        "TemporaryDirectory",
        lambda **_: nullcontext("/fixture/stage"),
    )
    monkeypatch.setattr(publication.GitReceiptPublisher, "_read", read)
    monkeypatch.setattr(publication.GitReceiptPublisher, "_run", git_transport)
    monkeypatch.setattr(publication.GitReceiptPublisher, "stage", candidate)
    with pytest.raises(publication.PublicationHold, match="unverified"):
        publish_receipts(planning_tree, remote, PROJECT, [item])
    assert pushes == [f"{'c' * 40}:{PLANNING}"] * 3
    assert fetches and fetches == cleanup * 4
    assert item.path not in planning_tree.commits[tip]


def test_read_only_replay_confirms_existing_receipt_and_cannot_create_one(repo_pair):
    work, git = repo_pair
    item = receipt()
    original = git.tip
    with pytest.raises(publication.PublicationHold, match="not confirmed"):
        publish_receipts(work.root, str(git.remote), PROJECT, [item], allow_write=False)
    assert git.tip == original

    tip = publish_receipts(work.root, str(git.remote), PROJECT, [item])
    assert (
        publish_receipts(work.root, str(git.remote), PROJECT, [item], allow_write=False)
        == tip
    )
    assert git.tip == tip


def test_publication_replays_marked_claude_without_rewriting_legacy_receipt(repo_pair):
    from dataclasses import asdict

    from aitm_usage.effort.session import PublicReceiptV2
    from aitm_usage.types import _decode

    checkout, git = repo_pair
    base = receipt()
    legacy = asdict(_decode(base.data, PublicReceipt))
    counts = TokenCounts(4, 3, 2, 1, 5, 1, 12)
    legacy.update(
        provider="claude",
        model="claude-opus-5-5",
        version="2.1.331",
        surface="print",
        role=Role.REVIEWER,
        coverage=Availability.PARTIAL,
        outcome=Outcome.COMPLETED,
        tokens=counts,
        rate_inputs=(counts,),
    )
    first = PublicationEntry(
        base.story,
        base.identity,
        1,
        _encode(PublicReceipt(**legacy), PublicReceipt).encode(),
    )
    legacy.update(
        schema="aitm.session-turn/v2",
        coverage=Availability.COMPLETE,
        rate_route="claude-api-standard-global",
        revision=2,
        previous_receipt_sha256=hashlib.sha256(first.data).hexdigest(),
    )
    second = PublicationEntry(
        first.story,
        first.identity,
        2,
        _encode(PublicReceiptV2(**legacy), PublicReceiptV2).encode(),
    )
    tip = publish_receipts(checkout.root, str(git.remote), PROJECT, [first, second])
    assert git.read(tip, first.path) == first.data
    assert git.read(tip, second.path) == second.data
    assert (
        publish_receipts(checkout.root, str(git.remote), PROJECT, [first, second])
        == tip
    )
