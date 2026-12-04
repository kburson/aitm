"""Exercise installed binding generation against independent worktree views."""

import json
import os
import sys
from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import Mock, call
from uuid import uuid4

import pytest
from typer.testing import CliRunner

from aitm_core.cli import bind, setup, sync
from aitm_core.cli.app import build_cli
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import (
    AttemptClosed,
    AttemptStarted,
    BindingPurpose,
    ClockChanged,
    RecoveryAuthority,
    SourceSnapshot,
)
from aitm_core.models.binding import StoryRef
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append
from aitm_core.services import preflight_policy
from aitm_core.setup import init as bootstrap
from aitm_core.store import binding_history
from aitm_core.store import workspace as workspace_module
from aitm_core.store.workspace import (
    AuthorityRef,
    AuthorityUnavailable,
    BindingConflict,
    BindRequest,
    Workspace,
)
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.c07 import DEFAULT
from tests.support.c11 import RECORDS, BootstrapRepository
from tests.unit.test_c15 import EVENTS, graduated

PLAN = ".aitm/stories/000/16/plan/current.md"


@pytest.fixture
def recovery_export(monkeypatch, tmp_path):
    repo = SimpleNamespace(common_directory=lambda: tmp_path / "common")
    calls = Mock()
    owner = Workspace(SimpleNamespace(repository=repo), filesystem=calls)
    request = SimpleNamespace(
        scope=StoryRef(story=16), purpose=BindingPurpose.IMPLEMENTATION
    )
    previous = SimpleNamespace(
        active=True,
        identity="binding",
        generation=3,
        worktree="/fixture/previous",
        paths=(
            SimpleNamespace(path=PLAN, digest="old"),
            SimpleNamespace(path="removed.md", digest="old"),
        ),
    )
    directory = owner.state / "recovery" / previous.identity / "3"
    selected = SimpleNamespace(identity="replacement", generation=4)
    monkeypatch.setattr(owner, "lock", nullcontext)
    monkeypatch.setattr(owner, "lookup", Mock(return_value=previous))
    monkeypatch.setattr(owner, "verify_binding_worktree", calls.verify_worktree)
    monkeypatch.setattr(owner, "_retry_implementation", Mock(return_value=None))
    monkeypatch.setattr(owner, "_implementation_claim", calls.claim_implementation)
    monkeypatch.setattr(owner, "_claim", calls.claim_unique)
    monkeypatch.setattr(binding_history, "claim_identity", lambda *_: "stable")
    monkeypatch.setattr(
        workspace_module, "uuid4", lambda: SimpleNamespace(hex="unique")
    )
    monkeypatch.setattr(workspace_module, "_atomic_write", calls.write_receipt)
    calls.claim_implementation.return_value = (selected, None)
    calls.claim_unique.return_value = selected
    return owner, request, previous, directory, selected, calls


def test_binding_export_precedes_bodies_and_receipt_on_stable_retry(recovery_export):
    owner, request, previous, directory, selected, calls = recovery_export
    export = directory / "stable"
    root = Path(previous.worktree)
    content = b"changed\x00bytes\r\n"
    interrupted = OSError("interrupted materialization")
    calls.read.side_effect = [content, content, None]
    calls.materialize.side_effect = [interrupted, None]
    prefix = [
        call.verify_worktree(previous),
        call.provision_recovery_export(export, reuse=True),
        call.read(root, PLAN),
        call.materialize(export, PLAN, content),
    ]
    with pytest.raises(OSError) as failed:
        owner.recover_binding(request, previous.identity, previous.generation)
    assert failed.value is interrupted
    assert calls.mock_calls == prefix

    calls.reset_mock()
    assert owner.recover_binding(request, previous.identity, previous.generation) == (
        selected,
        export,
    )
    assert calls.mock_calls == [
        *prefix,
        call.read(root, "removed.md"),
        call.write_receipt(
            export / "receipt.json",
            {"binding": "binding", "generation": 3, "removed": ["removed.md"]},
        ),
        call.claim_implementation(request, previous, export, "stable"),
    ]

    calls.reset_mock()
    owner._retry_implementation.return_value = (selected, export)
    assert owner.recover_binding(request, previous.identity, previous.generation) == (
        selected,
        export,
    )
    assert calls.mock_calls == []


def test_binding_export_refuses_stale_or_occupied_unique_destination(recovery_export):
    owner, request, previous, directory, selected, calls = recovery_export
    request.purpose = BindingPurpose.PLANNING
    with pytest.raises(BindingConflict, match="stale"):
        owner.recover_binding(request, previous.identity, previous.generation - 1)
    assert calls.mock_calls == []

    export = directory / "unique"
    occupied = FileExistsError(export)
    calls.provision_recovery_export.side_effect = occupied
    with pytest.raises(FileExistsError) as failed:
        owner.recover_binding(request, previous.identity, previous.generation)
    assert failed.value is occupied
    prefix = [
        call.verify_worktree(previous),
        call.provision_recovery_export(export, reuse=False),
    ]
    assert calls.mock_calls == prefix

    calls.reset_mock()
    calls.provision_recovery_export.side_effect = None
    calls.read.side_effect = [None, None]
    assert owner.recover_binding(request, previous.identity, previous.generation) == (
        selected,
        export,
    )
    assert calls.mock_calls[:2] == prefix
    assert calls.mock_calls[-1] == call.claim_unique(request, previous)


@pytest.fixture
def binding_worktrees(tmp_path, monkeypatch):
    active = True

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected C16 process launch: {event}")

    sys.addaudithook(guard)
    views = {}

    class BindingRepository(BootstrapRepository):
        def __init__(self, path, ref=None):
            if ref is None:
                super().__init__(path)
                self.git_directory = self.common
                views[path] = self
            else:
                self.__dict__.update(views[path].__dict__, ref=ref)

        def _run(self, *args, data=None):
            def ok(content=b""):
                return CompletedProcess(args, 0, content, b"")

            match args:
                case ("rev-parse", "--show-toplevel"):
                    return ok(os.fsencode(self.root) + b"\n")
                case ("rev-parse", "--absolute-git-dir"):
                    return ok(os.fsencode(self.git_directory) + b"\n")
                case ("worktree", "list", "--porcelain", "-z"):
                    return ok(
                        b"".join(
                            b"worktree "
                            + os.fsencode(path)
                            + b"\0"
                            + f"HEAD {self.refs[branch]}\0branch {branch}\0\0".encode()
                            for path, branch in self.checkouts.items()
                        )
                    )
                case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                    return ok(
                        b"".join(
                            name.encode() + b"\0" for name in sorted(self.trees[tree])
                        )
                    )
                case ("update-ref", "--stdin") if (
                    b"refs/aitm/binding-branches/" in data
                ):
                    (
                        start,
                        branch_option,
                        branch_row,
                        claim_option,
                        claim_row,
                        prepare,
                        commit,
                    ) = data.decode().splitlines()
                    assert (start, prepare, commit) == ("start", "prepare", "commit")
                    assert branch_option == claim_option == "option no-deref"
                    command, branch, revision = branch_row.split()
                    create, marker, held = claim_row.split()
                    assert command == create == "create"
                    assert branch.startswith("refs/heads/")
                    assert marker.startswith("refs/aitm/binding-branches/")
                    assert held == revision and revision in self.available
                    if branch in self.refs or marker in self.refs:
                        return CompletedProcess(
                            args, 1, b"", b"Fixture ref already exists"
                        )
                    self.refs.update({branch: revision, marker: held})
                    return ok()
                case _:
                    return super()._run(*args, data=data)

    repo = BindingRepository(tmp_path / "writer")

    def add_worktree(path, branch):
        checkout = repo.checkout(path, branch)
        checkout.git_directory = repo.common / "worktrees" / path.name
        checkout.git_directory.mkdir(parents=True)
        views[path] = checkout
        return checkout.root

    def repository(path, ref):
        return BindingRepository(path.resolve(), ref)

    for module in (bind, bootstrap, setup, sync):
        monkeypatch.setattr(module, "Repository", repository)

    def cli(root, *arguments):
        with monkeypatch.context() as patch:
            patch.chdir(root)
            result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return json.loads(result.stdout)

    try:
        yield repo, add_worktree, cli, repository
    finally:
        active = False


def set_attempt_boundary(repository, binding, *, start):
    installation, _ = bootstrap._active_installation(repository)
    store = installation.repository
    policy = preflight_policy(installation).policy
    assert policy is not None
    before = store.tip()
    raw = store.read_blobs(before.tree, (EVENTS,))[EVENTS]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    now = datetime.now(UTC)
    context = EventContext(
        uuid4().hex,
        OperationOwner(actor=EventActor(kind="tool")),
        now.isoformat(),
        policy.source.digest,
    )
    coordinates = {"attempt": binding["attempt"], "generation": binding["generation"]}
    if start:
        kind = "core.attempt.started"
        record = AttemptStarted(
            **coordinates,
            plan_generation=1,
            source=SourceSnapshot(**binding["source"]),
            binding=binding["identity"],
            allowance_millis=1000,
        )
        prior, mode = None, "active"
    else:
        kind = "core.attempt.closed"
        record = AttemptClosed(
            **coordinates,
            from_clock="active",
            disposition="abandoned",
            reason="fixture authorizes a fresh scrap attempt",
        )
        prior, mode = "active", "terminal-closed"
    clock = ClockChanged(
        **coordinates,
        cause_event_id=f"{context.operation}:boundary:16",
        **{"from": prior, "to": mode},
        observed_at=now,
        used_millis=0,
    )
    append = _append(
        context,
        state,
        raw,
        [(kind, record, "boundary"), ("core.attempt.clock.changed", clock, "clock")],
        include_null_data=True,
    )
    current = store.create_commit(
        before,
        {EVENTS: raw + b"\n".join(append.records) + b"\n"},
        "fixture attempt boundary",
    )
    assert store.compare_and_swap(current.revision, before.revision)


def test_binding_generation(binding_worktrees, policy_inputs, tmp_path, monkeypatch):
    repo, add_worktree, cli, repository = binding_worktrees
    root = repo.root
    proposal = cli(
        root,
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--planning-branch",
        "project/records",
        *policy_inputs,
    )
    assert proposal["publication"] == "pending"
    repo.land_policy()
    assert cli(root, "init")["local"] == "completed"
    store = repository(root, RECORDS)
    prior = store.tip()
    candidate = store.create_commit(
        prior, {EVENTS: graduated(), PLAN: b"Original plan\n"}, "seed"
    )
    assert store.compare_and_swap(candidate.revision, prior.revision)
    code = repo.refs[DEFAULT]

    author = add_worktree(tmp_path / "author", "refs/heads/author")
    other = add_worktree(tmp_path / "other", "refs/heads/other")
    repo.refs["refs/heads/planning-derived"] = candidate.revision
    before = repo._git("worktree", "list", "--porcelain", "-z")
    claimed = cli(author, "bind", "16", "--session", "alpha", "--path", PLAN)
    assert claimed["local"] == "completed", claimed
    receipt = json.loads(claimed["evidence"][0])
    assert receipt["generation"] == 1
    mirror = author / ".aitm/.state/16.json"
    original_mirror = mirror.read_bytes()
    observed = json.loads(original_mirror)
    assert observed["binding"] == receipt["identity"]
    assert observed["generation"] == 1
    assert "active" not in observed
    assert (author / PLAN).read_bytes() == b"Original plan\n"
    (author / PLAN).write_bytes(b"Unsaved plan\n")
    competing = cli(other, "bind", "16", "--session", "beta", "--path", PLAN)
    assert competing["local"] == "conflict", competing
    assert not (other / PLAN).exists()
    absent = cli(other, "bind", "16", "--evidence", "--session", "beta")
    assert absent["local"] in {"unavailable", "refused"}, absent

    recovered = cli(
        other,
        "bind",
        "16",
        "--session",
        "beta",
        "--recover",
        receipt["identity"],
        "--generation",
        "1",
    )
    assert recovered["local"] == "completed", recovered
    receipt2 = json.loads(recovered["evidence"][0])
    assert receipt2["generation"] == 2
    assert mirror.read_bytes() == original_mirror
    assert json.loads((other / ".aitm/.state/16.json").read_bytes())["generation"] == 2
    assert (author / PLAN).read_bytes() == b"Unsaved plan\n"
    assert (other / PLAN).read_bytes() == b"Original plan\n"
    assert (Path(recovered["evidence"][1]) / PLAN).read_bytes() == b"Unsaved plan\n"
    stale = cli(
        author,
        "bind",
        "16",
        "--session",
        "alpha",
        "--recover",
        receipt["identity"],
        "--generation",
        "1",
    )
    assert stale["local"] == "conflict", stale
    assert repo._git("worktree", "list", "--porcelain", "-z") == before
    assert repo.refs[DEFAULT] == code

    tree = repo.read_tree(code).tree
    source = ("--commit", code, "--tree", tree)
    recovered_lease = ("--recover", receipt["identity"], "--generation", "2")
    declined = cli(
        other,
        "bind",
        "16",
        "--implementation",
        "--session",
        "beta",
        "--attempt",
        "attempt-1",
        "--branch",
        DEFAULT,
        *source,
        *recovered_lease,
    )
    assert declined["local"] == "integrity-error", declined
    planning = store.tip()
    planning_commit, planning_tree = planning.revision, planning.tree
    wrong_history = cli(
        other,
        "bind",
        "16",
        "--implementation",
        "--session",
        "beta",
        "--attempt",
        "attempt-1",
        "--branch",
        "refs/heads/planning-derived",
        "--commit",
        planning_commit,
        "--tree",
        planning_tree,
        *recovered_lease,
    )
    assert wrong_history["local"] == "conflict", wrong_history
    implementation = cli(
        other,
        "bind",
        "16",
        "--implementation",
        "--session",
        "beta",
        "--attempt",
        "attempt-1",
        "--branch",
        "refs/heads/other",
        *source,
        *recovered_lease,
    )
    assert implementation["local"] == "completed", implementation
    claim = json.loads(implementation["evidence"][0])
    assert claim["branch"] == "refs/heads/other"
    assert claim["source"] == {"commit": code, "tree": tree}

    set_attempt_boundary(repository(other, RECORDS), claim, start=True)
    (other / PLAN).write_bytes(b"Refactor retains authored work\n")
    refactored = cli(
        other,
        "bind",
        "16",
        "--implementation",
        "--session",
        "beta",
        "--attempt",
        "attempt-1",
        "--branch",
        claim["branch"],
        "--branch-mode",
        "refactor",
        "--recover",
        claim["identity"],
        "--generation",
        "3",
        *source,
    )
    assert refactored["local"] == "completed", refactored
    assert (other / PLAN).read_bytes() == b"Refactor retains authored work\n"
    assert (
        Path(refactored["evidence"][1]) / PLAN
    ).read_bytes() == b"Refactor retains authored work\n"
    refactored_claim = json.loads(refactored["evidence"][0])
    set_attempt_boundary(repository(other, RECORDS), refactored_claim, start=False)
    scrapped = cli(
        other,
        "bind",
        "16",
        "--implementation",
        "--session",
        "beta",
        "--attempt",
        "attempt-2",
        "--branch",
        "refs/heads/replacement",
        "--branch-mode",
        "scrap",
        "--recover",
        claim["identity"],
        "--generation",
        "4",
        *source,
    )
    assert scrapped["local"] == "completed", scrapped
    assert repo.refs["refs/heads/replacement"] == code
    assert repo.refs[claim["branch"]] == code
    assert repo._git("worktree", "list", "--porcelain", "-z") == before

    retired = json.loads(scrapped["evidence"][0])
    installation, _ = bootstrap._active_installation(repository(other, RECORDS))
    workspace = Workspace(installation)
    authority = RecoveryAuthority(
        purpose=BindingPurpose.EVIDENCE,
        authority_id="approved-recovery",
        attempt="attempt-2",
        ended_generation=retired["generation"],
        source=SourceSnapshot(commit=code, tree=tree),
        allowed=("managed-verification",),
    )
    request = BindRequest(
        installation=installation,
        scope=StoryRef(story=16),
        purpose=BindingPurpose.EVIDENCE,
        session="evidence-session",
        attempt=authority.attempt,
        source=authority.source,
        authority=AuthorityRef(
            authority.authority_id,
            lambda key: authority if key == authority.authority_id else None,
        ),
        capabilities=("managed-verification",),
    )
    with pytest.raises(AuthorityUnavailable):
        workspace.recover_binding(
            replace(request, capabilities=("expand",)),
            retired["identity"],
            retired["generation"],
        )
    monkeypatch.chdir(other)
    result = bind.handle(
        ("bind",),
        (
            "16",
            "--evidence",
            "--session",
            "evidence-session",
            "--attempt",
            authority.attempt,
            "--commit",
            code,
            "--tree",
            tree,
            "--authority",
            authority.authority_id,
            "--capability",
            "managed-verification",
            "--recover",
            retired["identity"],
            "--generation",
            str(retired["generation"]),
        ),
        authority_lookup=request.authority.lookup,
    )
    assert result.local == "completed", result.evidence
    effective = json.loads(result.evidence[0])
    assert effective["generation"] == retired["generation"] + 1
    assert effective["paths"] == []
    assert effective["branch"] is None
    assert effective["capabilities"] == ["managed-verification"]

    evidence_lease = (
        "16",
        "--binding",
        effective["identity"],
        "--generation",
        str(effective["generation"]),
        "--session",
        "evidence-session",
    )
    plan_before_release = repo.refs[RECORDS]
    assert cli(other, "sync", *evidence_lease)["local"] == "integrity-error"
    selected = cli(other, "unbind", *evidence_lease, "--path", PLAN)
    assert selected["local"] == "integrity-error", selected
    assert cli(author, "unbind", *evidence_lease)["local"] == "conflict"
    released = cli(other, "unbind", *evidence_lease)
    assert released["local"] == "completed", released
    assert repo.refs[RECORDS] == plan_before_release
    assert (other / PLAN).read_bytes() == b"Refactor retains authored work\n"
    assert cli(other, "unbind", *evidence_lease)["local"] == "conflict"
    next_holder = cli(root, "bind", "16", "--session", "new-planning-holder")
    assert next_holder["local"] == "completed", next_holder
    assert (
        json.loads(next_holder["evidence"][0])["generation"]
        == effective["generation"] + 1
    )
