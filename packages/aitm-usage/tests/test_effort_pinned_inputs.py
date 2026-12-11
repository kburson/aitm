import json
import os
import shutil
import subprocess
import sys
import zlib
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from pinned_evidence_fixture import PinnedEvidence
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from test_effort_pinned_coverage import WINDOW
from test_effort_session_publication import PROJECT, STORY, git, receipt

from aitm_usage.effort import pinned_inputs
from aitm_usage.effort.pinned_coverage import MAX_INPUT_BLOB_BYTES, canonical
from aitm_usage.effort.pinned_inputs import read_inputs
from aitm_usage.effort.receipts import TimeBasis
from aitm_usage.effort.session import PublicReceipt
from aitm_usage.effort.store import EffortError
from aitm_usage.types import _decode, _encode


def pin(repo):
    if isinstance(repo, PinnedEvidence):
        return repo.pin()
    git(repo, "add", ".aitm")
    git(repo, "commit", "-m", "pin evidence")
    return git(repo, "rev-parse", "HEAD")


def write(repo: Path | PinnedEvidence, relative: str, raw: bytes):
    if isinstance(repo, PinnedEvidence):
        repo.write(relative, raw)
        return None
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


def append(repo, relative, raw):
    if isinstance(repo, PinnedEvidence):
        repo.append(relative, raw)
    else:
        with (repo / relative).open("ab") as target:
            target.write(raw)


def at(hour, minute=0):
    return datetime(2026, 11, 25, hour, minute, tzinfo=UTC)


def add_receipt(repo, identity="a" * 64, *, rev=1, prev=None, **fields):
    entry = receipt(identity=identity, revision=rev, previous=prev)
    native = _decode(entry.data, PublicReceipt)
    args = (
        dict(
            started_at=at(0, 5),
            ended_at=at(1),
            observed_at=at(2),
            time_basis=TimeBasis.NATIVE,
        )
        | fields
    )
    raw = _encode(replace(native, **args), PublicReceipt).encode()
    write(repo, entry.path, raw)
    return sha256(raw).hexdigest()


def add_coverage(
    repo,
    *,
    state="observed",
    register=True,
    file=True,
    mismatch=False,
    supersedes=None,
    timing=None,
    invalid_fact=None,
    extra_attempt=None,
):
    record = {
        "schema": "aitm.story-effort-coverage/v1",
        "project": str(PROJECT),
        "story": 457,
        "window": WINDOW,
        "admission": "closed",
        "attempts": [{"attempt": "5" * 64, "state": state}],
        "unattributed": 0,
        "verified_no_work": False,
        "supersedes": supersedes,
        "attestation_sha256": "f" * 64,
    }
    if timing is not None:
        record["timing"] = timing
    if extra_attempt is not None:
        record["attempts"].append({"attempt": extra_attempt, "state": "observed"})
    raw = canonical(record)
    digest = sha256(raw).hexdigest()
    path = f"attachments/effort/coverage/{digest}.json"
    if file:
        write(repo, f"{STORY}/{path}", raw)
    if register:
        fact = {
            "v": 0,
            "ts": at(2, 1).isoformat(),
            "type": "core.evidence.recorded",
            "story": 457,
            "actor": {"kind": "agent"},
            "provenance": {"route": "manual-bootstrap", "runtime_transition": False},
            "data": {
                "kind": "story-effort-coverage",
                "path": path,
                "sha256": "b" * 64 if mismatch else digest,
                "scope": {"story": 457, "project": str(PROJECT)},
                "window": WINDOW,
            },
        }
        if invalid_fact == "data":
            fact["data"]["extra"] = True
        elif invalid_fact == "premature":
            fact["ts"] = at(1, 59).isoformat()
        elif invalid_fact == "chronology":
            fact["recorded_at_utc"] = at(2).isoformat()
        elif invalid_fact is not None:
            del fact[invalid_fact]
        append(repo, f"{STORY}/events.jsonl", json.dumps(fact).encode() + b"\n")
    return digest


def test_pinned_inputs_cutoff_and_window_edges(pinned_evidence):
    repo = pinned_evidence(STORY, 457)
    older = add_receipt(repo)
    add_receipt(repo, rev=2, prev=older, observed_at=at(2, 1))
    add_receipt(repo, "b" * 64, attempt="6" * 64, started_at=at(1), ended_at=at(1, 5))
    add_receipt(
        repo, "c" * 64, attempt="7" * 64, started_at=at(0, 50), ended_at=at(1, 5)
    )
    result = read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
    assert [(r["identity"], r["revision"]) for r in result.receipts] == [("a" * 64, 1)]
    assert {r["reason"] for r in result.manifest["excluded"]} == {
        "after-cutoff",
        "outside-window",
        "crossing-window",
    }
    assert "crossing-window" in result.gaps and result.coverage is None


@pytest.mark.parametrize(
    ("register", "file", "mismatch", "gap"),
    [
        (False, True, False, "coverage-missing"),
        (True, False, False, "coverage-file-missing"),
        (True, True, True, "coverage-digest-mismatch"),
    ],
)
def test_coverage_requires_matching_registration(
    pinned_evidence, register, file, mismatch, gap
):
    repo = pinned_evidence(STORY, 457)
    add_receipt(repo)
    add_coverage(repo, register=register, file=file, mismatch=mismatch)
    result = read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
    assert result.coverage is None and gap in result.gaps
    assert len(result.receipts) == 1


@pytest.mark.parametrize(
    "invalid", ["v", "ts", "actor", "provenance", "data", "premature", "chronology"]
)
def test_closed_coverage_requires_a_typed_evidence_fact(pinned_evidence, invalid):
    repo = pinned_evidence(STORY, 457)
    add_receipt(repo)
    add_coverage(repo, invalid_fact=invalid)
    result = read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
    assert result.coverage is None
    assert result.gaps == ("coverage-invalid-registration",)


def test_new_pin_withdrawal_removes_older_visible_attempt(pinned_evidence):
    repo = pinned_evidence(STORY, 457)
    add_receipt(repo)
    digest = add_coverage(repo)
    old_pin = pin(repo)
    add_coverage(repo, state="withdrawn", supersedes=digest)
    new_pin = pin(repo)
    assert len(read_inputs(repo, PROJECT, 457, old_pin, WINDOW).receipts) == 1
    result = read_inputs(repo, PROJECT, 457, new_pin, WINDOW)
    assert result.receipts == ()
    assert result.manifest["excluded"][0]["reason"] == "withdrawn"


def test_refuses_broken_lineage_and_inexact_commit(pinned_evidence):
    repo = pinned_evidence(STORY, 457)
    add_receipt(repo, rev=2, prev="f" * 64)
    commit = pin(repo)
    with pytest.raises(EffortError, match="lineage"):
        read_inputs(repo, PROJECT, 457, commit, WINDOW)
    with pytest.raises(EffortError, match="commit"):
        read_inputs(repo, PROJECT, 457, "HEAD", WINDOW)


@pytest.mark.parametrize("problem", ["path", "mode", "size", "project", "placement"])
def test_pin_refuses_invalid_target_receipt_evidence(pinned_evidence, problem):
    entry = receipt()
    repo = pinned_evidence(STORY, 457)
    if problem == "mode":
        write(repo, "link-fixture", b"private-target")
        repo.write(entry.path, b"private-target", mode="120000")
        with pytest.raises(EffortError, match="normal pinned evidence file"):
            read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
        return

    if problem == "path":
        write(repo, entry.path + "~", b"disallowed")
    elif problem == "size":
        write(repo, entry.path, b"0" * (MAX_INPUT_BLOB_BYTES + 1))
    elif problem == "project":
        add_receipt(repo, project=type(PROJECT)(int=1))
    else:
        add_receipt(repo)
        write(repo, entry.path.replace("/457/", "/458/"), b"unread foreign blob")
    with pytest.raises(EffortError, match="path|normal|limits|scope|another story"):
        read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)


def test_coverage_fork_and_cutoff_crossing_lineage_remain_explicit(pinned_evidence):
    repo = pinned_evidence(STORY, 457)
    older = add_receipt(repo, observed_at=at(2, 1))
    add_receipt(repo, rev=2, prev=older, observed_at=at(2))
    add_coverage(repo)
    add_coverage(repo, state="withdrawn")
    result = read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
    assert result.coverage is None and result.receipts == ()
    assert set(result.gaps) == {"coverage-conflict", "cutoff-lineage"}


def test_pinned_git_refuses_relative_executable_before_launch(tmp_path):
    def unexpected_launch(*_, **options):
        del options
        pytest.fail("Git launched before validating the selected executable")

    with pytest.raises(EffortError, match="absolute Git executable path"):
        pinned_inputs.PinnedTree(
            tmp_path,
            "1" * 40,
            git_executable=Path("tools") / "git",
            start_process=unexpected_launch,
        )


def test_pin_bounds_recursive_path_stream(monkeypatch):
    repo = PinnedEvidence(STORY, 457)
    add_receipt(repo)
    commit = pin(repo)
    coordinate = SimpleNamespace(repository=repo.path, commit=commit)
    listing = ("ls-tree", "-rz", "--name-only", commit, "--", STORY)
    executable = repo.path / "alternate git"
    monkeypatch.setenv("GIT_DIR", "/foreign")
    monkeypatch.setenv("GIT_TRACE2_EVENT", "/foreign/trace")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "https:ssh")
    pipes = {}
    listing_reads = []
    killed = []

    class Child:
        def __init__(self, command, stdout):
            self.command = command
            self.stdout = stdout
            self.status = None

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def wait(self, *, timeout):
            assert timeout > 0
            self.status = 0
            return self.status

        def poll(self):
            return self.status

        def kill(self):
            assert self.status is None
            killed.append(self.command)
            self.status = -9

    def popen(command, *, env, stdin, stdout, stderr):
        assert command[:3] == [str(executable), "-C", str(repo.path)]
        assert (stdin, stdout, stderr) == (
            subprocess.DEVNULL,
            subprocess.PIPE,
            subprocess.DEVNULL,
        )
        assert {key: value for key, value in env.items() if key.startswith("GIT_")} == {
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_ALLOW_PROTOCOL": "",
            "GIT_LITERAL_PATHSPECS": "1",
        }
        args = tuple(command[3:])
        raw = repo.response(coordinate, *args, limit=4096)
        fd = len(pipes)
        pipes[fd] = (args, BytesIO(raw))
        return Child(args, SimpleNamespace(fileno=lambda: fd))

    def read_pipe(fd, size):
        args, reader = pipes[fd]
        if args == listing:
            listing_reads.append(size)
        return reader.read(size)

    monkeypatch.setattr(
        pinned_inputs, "os", SimpleNamespace(environ=os.environ, read=read_pipe)
    )
    monkeypatch.setattr(pinned_inputs, "_MAX_INPUT_TOTAL", 1)
    with pytest.raises(EffortError, match="listing exceeds"):
        pinned_inputs.PinnedTree(
            repo.path, commit, git_executable=executable, start_process=popen
        ).paths(STORY)
    assert listing_reads == [2]
    assert killed == [listing]


def test_pinned_git_refuses_only_verified_cached_non_tree_ancestors(monkeypatch):
    repo = PinnedEvidence("reports", 457)
    repo.write("reports/link", b"document.bin", mode="120000")
    repo.write("reports/document.bin", b"exact file")
    repo.write("reports/cold/leaf.bin", b"exact descendant")
    commit = repo.pin()
    calls = []

    def read(tree, *args, **kwargs):
        calls.append(args)
        return repo.response(tree, *args, **kwargs)

    monkeypatch.setattr(pinned_inputs.PinnedTree, "_read", read)
    pinned = pinned_inputs.PinnedTree(repo.path, commit)
    with pytest.raises(EffortError, match="normal pinned evidence directory"):
        pinned.read("reports/link/first", optional=True)
    assert calls[1:] == [
        ("ls-tree", "-ztl", commit, "--", "reports/link/first"),
        ("ls-tree", "-ztl", commit, "--", "reports/link"),
    ]

    assert pinned.read("reports/document.bin") == b"exact file"
    calls.clear()
    for descendant in ("reports/link/second", "reports/document.bin/child"):
        with pytest.raises(EffortError, match="normal pinned evidence directory"):
            pinned.read(descendant, optional=True)
    assert calls == []

    assert pinned.read("reports/cold/leaf.bin") == b"exact descendant"
    assert calls[0] == ("ls-tree", "-ztl", commit, "--", "reports/cold/leaf.bin")

    assert pinned.read("reports/absent", optional=True) is None
    calls.clear()
    assert pinned.read("reports/absent/leaf.bin", optional=True) is None
    assert calls == [("ls-tree", "-ztl", commit, "--", "reports/absent/leaf.bin")]


def test_native_pinned_git_reads_exact_bytes(tmp_path, monkeypatch):
    selected_git = (
        os.environ.get("AITM_GIT_OBSERVER_CALIBRATION_BINARY")
        if sys.platform == "darwin"
        else None
    )
    if selected_git is None:
        search_path = "/usr/bin" if sys.platform == "darwin" else None
        git = shutil.which("git", path=search_path)
        assert git is not None
        executable = Path(git).absolute()
    else:
        executable = Path(selected_git)

    metadata = tmp_path / ".git"
    (metadata / "objects").mkdir(parents=True)
    (metadata / "refs" / "heads").mkdir(parents=True)
    (metadata / "HEAD").write_bytes(b"ref: refs/heads/trunk\n")
    (metadata / "config").write_bytes(
        b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    )

    def seed(kind, body):
        content = kind + b" " + str(len(body)).encode() + b"\0" + body
        oid = sha1(content).hexdigest()
        folder = metadata / "objects" / oid[:2]
        folder.mkdir(exist_ok=True)
        (folder / oid[2:]).write_bytes(zlib.compress(content))
        return oid

    exact = b"\x00\xfffirst\r\nsecond\n"
    path = "reports/[draft].bin"
    blob = seed(b"blob", exact)
    symlink = seed(b"blob", b"[draft].bin")
    subtree = seed(
        b"tree",
        b"100644 [draft].bin\0"
        + bytes.fromhex(blob)
        + b"120000 linked\0"
        + bytes.fromhex(symlink),
    )
    tree = seed(b"tree", b"40000 reports\0" + bytes.fromhex(subtree))
    fixture = b"Fixture <fixture@example.invalid> 1795622400 +0000"
    commit = seed(
        b"commit",
        b"tree "
        + tree.encode()
        + b"\nauthor "
        + fixture
        + b"\ncommitter "
        + fixture
        + b"\n\nfixture\n",
    )
    (metadata / "refs" / "heads" / "trunk").write_bytes(commit.encode() + b"\n")

    working = tmp_path / path
    working.parent.mkdir()
    working.write_bytes(b"uncommitted workspace bytes")
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "wrong repository"))
    trace = tmp_path / "git-trace.jsonl"

    def start_process(command, *, env, **kwargs):
        if selected_git is not None:
            assert command[0] == selected_git
        return subprocess.Popen(
            command,
            env=env
            | {
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_TRACE2_EVENT": str(trace),
            },
            **kwargs,
        )

    pinned = pinned_inputs.PinnedTree(
        tmp_path, commit, git_executable=executable, start_process=start_process
    )
    assert pinned.read(path) == exact
    assert pinned.read("reports/missing.bin", optional=True) is None
    with pytest.raises(EffortError, match="normal pinned evidence file"):
        pinned.read("reports/linked", optional=True)
    with pytest.raises(EffortError, match="normal pinned evidence directory"):
        pinned.read("reports/linked/child", optional=True)
    with pytest.raises(EffortError, match="normal pinned evidence directory"):
        pinned.read(f"{path}/child", optional=True)
    with pytest.raises(EffortError, match="exceeds read limits"):
        pinned.read(path, limit=len(exact) - 1)
    assert working.read_bytes() == b"uncommitted workspace bytes"
    events = [json.loads(line) for line in trace.read_bytes().splitlines()]
    starts = [event["argv"][3:] for event in events if event["event"] == "start"]
    assert starts == [
        ["rev-parse", "--verify", f"{commit}^{{commit}}"],
        ["ls-tree", "-ztl", commit, "--", path],
        ["cat-file", "blob", blob],
        ["ls-tree", "-ztl", commit, "--", "reports/missing.bin"],
        ["ls-tree", "-ztl", commit, "--", "reports/linked"],
    ]
    assert not any(event["event"] == "child_start" for event in events)


@pytest.mark.parametrize(
    "issue", [None, "late-admission", "missing-source", "late-observation", "duplicate"]
)
def test_timing_joins_require_registered_actor_and_wait_evidence(
    pinned_evidence, issue
):
    repo = pinned_evidence(STORY, 457)
    add_receipt(repo)
    path = "attachments/timing/fixture-457.json"
    shared = {
        "actor": "agent-1",
        "turn": "fixture-turn-1",
        "phase": "implement",
        "role": "implementer",
        "attempt": "fixture-attempt",
        "coverage": "complete",
    }
    source_record = {
        "schema": "aitm.story-timing-receipt/v1",
        "project": "aitm",
        "subject": 457,
        "batch": "fixture",
        "recorded_at_utc": at(1, 5).isoformat(),
        "source": {"ref": "manual:fixture"},
        "observations": [
            shared
            | {
                "observation_id": "fixture.turn",
                "kind": "agent-turn",
                "basis": "verified-turn-boundaries",
                "start_utc": at(0, 5).isoformat(),
                "end_utc": at(1).isoformat(),
            },
            shared
            | {
                "observation_id": "fixture.wait",
                "kind": "owner-wait",
                "basis": "verified-owner-request-response",
                "start_utc": at(0, 20).isoformat(),
                "end_utc": at(0, 40).isoformat(),
            },
        ],
    }
    if issue == "missing-source":
        del source_record["source"]
    elif issue == "late-observation":
        source_record["observations"][0]["recorded_at_utc"] = at(2, 1).isoformat()
    source = canonical(source_record)
    write(repo, f"{STORY}/{path}", source)
    sha = sha256(source).hexdigest()
    event = {
        "v": 0,
        "ts": (at(2, 1) if issue == "late-admission" else at(1, 5)).isoformat(),
        "story": 457,
        "type": "core.evidence.recorded",
        "actor": {"kind": "agent", "harness": "codex"},
        "provenance": {"route": "manual-bootstrap", "runtime_transition": False},
        "data": {
            "kind": "story-timing-receipt",
            "path": path,
            "sha256": sha,
            "scope": {"project": "aitm", "story": 457},
        },
    }
    append(repo, f"{STORY}/events.jsonl", json.dumps(event).encode() + b"\n")
    join = {
        "attempt": "5" * 64,
        "path": path,
        "sha256": sha,
        "project": "aitm",
        "observation": "fixture.turn",
        "clock": "f" * 64,
        "waits": ["fixture.wait"],
    }
    joins = [join]
    extra = "6" * 64 if issue == "duplicate" else None
    if extra is not None:
        add_receipt(repo, "b" * 64, attempt=extra)
        joins.append(join | {"attempt": extra})
    add_coverage(repo, timing=joins, extra_attempt=extra)
    result = read_inputs(repo, PROJECT, 457, pin(repo), WINDOW)
    assert result.coverage is not None and len(result.receipts) == len(joins)
    if issue is not None:
        assert result.timing == () and result.gaps == ("timing-evidence-invalid",)
    else:
        assert result.timing == (
            {
                "attempt": "5" * 64,
                "actor": "agent-1",
                "clock": "f" * 64,
                "start": at(0, 5).isoformat(),
                "end": at(1).isoformat(),
                "owner_waits": [
                    {"start": at(0, 20).isoformat(), "end": at(0, 40).isoformat()}
                ],
            },
        )
        assert result.manifest["timing"] == [{"path": f"{STORY}/{path}", "sha256": sha}]
