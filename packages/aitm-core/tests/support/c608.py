"""Seed one exact implementation lease and its authoritative event history."""

import os
from datetime import datetime
from hashlib import sha256
from json import dumps, loads
from subprocess import CompletedProcess

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptStarted, ClockChanged, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.evidence import ImplementationSession, SessionStarted
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.reviews.topology import Participant
from aitm_core.rules.trips import _append
from aitm_core.services import preflight_policy
from aitm_core.store.workspace import Workspace
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import WORKFLOW
from tests.support.lifecycle_workflows import seed_planning
from tests.unit.test_c15 import graduated

BRANCH = "refs/heads/verification"


def seed_implementation(publication_workspace, monkeypatch):
    path = story_event_path(16)
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(PROFILE).hexdigest(),
        "state_id": "dev",
        "label": "Implement",
    }
    raw = dumps(initial).encode() + b"\n"
    fixture = publication_workspace({path: raw})
    repo, anchor = fixture.repo, fixture.installation
    repo.code = repo.create_commit(repo.code, {WORKFLOW: PROFILE}, "Fixture policy")
    repo.outbound[BRANCH] = repo.code.revision
    source = SourceSnapshot(commit=repo.code.revision, tree=repo.code.tree)
    binding = Binding(
        identity="fixture-c608-binding",
        generation=1,
        anchor=anchor.store,
        scope=StoryRef(story=16),
        purpose="implementation",
        session="writer",
        worktree=str(repo.root),
        git_directory=str(repo.root),
        planning=SourceSnapshot(commit=repo.tip().revision, tree=repo.tip().tree),
        paths=(),
        attempt="fixture-attempt",
        branch=BRANCH,
        source=source,
    )
    original_run = repo._run

    def observe(*args, data=None):
        match args:
            case ("check-ref-format", ref) if ref == BRANCH:
                assert data is None
                return CompletedProcess(args, 0, b"", b"")
            case ("symbolic-ref", "-q", ref) if ref == BRANCH:
                assert data is None
                return CompletedProcess(args, 1, b"", b"")
            case ("worktree", "list", "--porcelain", "-z"):
                assert data is None
                output = (
                    b"worktree "
                    + os.fsencode(repo.root)
                    + b"\0HEAD "
                    + repo.outbound[BRANCH].encode()
                    + b"\0branch "
                    + BRANCH.encode()
                    + b"\0\0"
                )
                return CompletedProcess(args, 0, output, b"")
            case _:
                return original_run(*args, data=data)

    monkeypatch.setattr(repo, "_run", observe)
    configured = preflight_policy(anchor)
    assert configured.policy is not None and configured.policy.revision == source.commit
    session = SessionStarted(
        session=binding.session,
        generation=binding.generation,
        attempt=binding.attempt,
        purpose=binding.purpose,
        binding=binding.identity,
        worktree=binding.worktree,
        branch=binding.branch,
        head=source.commit,
        allowed_paths=(),
        implementation=ImplementationSession(
            authority_store=anchor.store.store_uuid,
            source=source,
            participant=Participant("declared", "writer", "author"),
        ),
    )
    started = AttemptStarted(
        attempt=binding.attempt,
        generation=1,
        plan_generation=1,
        source=source,
        binding=binding.identity,
        allowance_millis=3000,
    )
    clock = ClockChanged(
        attempt=binding.attempt,
        generation=1,
        cause_event_id="fixture-c608:open:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    context = EventContext(
        "fixture-c608", OWNER, STAMP, configured.policy.source.digest
    )
    append = _append(
        context,
        fold(raw.splitlines(keepends=True), core_reducers()),
        raw,
        [
            ("core.session.started", session, "holder"),
            ("core.attempt.started", started, "open"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
        include_null_data=True,
    )
    seed_planning(repo, {path: raw + b"\n".join(append.records) + b"\n"})
    workspace = Workspace(anchor)
    with workspace.lock():
        workspace.persist(binding)
        assert (
            workspace.require(binding.scope, binding.identity, 1, binding.session)
            == binding
        )
    return fixture, binding
