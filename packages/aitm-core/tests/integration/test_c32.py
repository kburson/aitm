"""Qualify installed execution admission against the authoritative Git ref."""

from dataclasses import replace
from datetime import datetime, timedelta
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

from aitm_core.activity import ActivityObservation, ingest_activity
from aitm_core.events import core_reducers, fold
from aitm_core.ext.api import ProducerRef
from aitm_core.models.attempts import AttemptStarted, ClockChanged
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    commit_file,
    git,
)
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c16 import cli
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.unit.test_c15 import graduated


def installed_attempt(topology, *, participant_args=(), delivery_target=None):
    anchor = topology.policy.installation
    code = commit_file(topology.code, WORKFLOW, PROFILE)
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")

    def append_planning(path, content):
        git(topology.planning, "pull", "-q", "--ff-only", "origin", PLANNING)
        return topology.advance_planning(path, content)

    return bind_attempt(
        anchor,
        code,
        append_planning,
        participant_args=participant_args,
        delivery_target=delivery_target,
    )


def bind_attempt(
    anchor,
    code,
    advance_planning,
    *,
    participant_args=(),
    delivery_target=None,
    workflow=PROFILE,
):
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(workflow).hexdigest(),
        "state_id": "dev",
        "label": "Implement",
    }
    if delivery_target is not None:
        initial["data"]["delivery_target"] = delivery_target
    raw = dumps(initial).encode() + b"\n"
    event_path = story_event_path(16)
    advance_planning(event_path, raw)
    policy = preflight_policy(anchor).policy
    assert policy is not None
    state_directory(anchor.repository).mkdir(parents=True, exist_ok=True)
    _record_installation(anchor, policy.revision)
    root = anchor.repository.root
    tree = anchor.repository.read_tree(code).tree
    result = cli(
        root,
        "bind",
        "16",
        "--implementation",
        "--session",
        "writer",
        *participant_args,
        "--attempt",
        "fixture-attempt",
        "--branch",
        "refs/heads/verification",
        "--branch-mode",
        "create",
        "--commit",
        code,
        "--tree",
        tree,
    )
    assert result["local"] == "completed", result["evidence"]
    binding = Binding.model_validate_json(result["evidence"][0])
    anchor = replace(anchor, repository=Repository(Path(binding.worktree), PLANNING))
    tip = anchor.repository.tip()
    raw = anchor.repository.read_blobs(tip.tree, (event_path,))[event_path]
    attempt = AttemptStarted(
        attempt=binding.attempt,
        generation=binding.generation,
        plan_generation=1,
        source=binding.source,
        binding=binding.identity,
        allowance_millis=3000,
    )
    clock = ClockChanged(
        attempt=attempt.attempt,
        generation=attempt.generation,
        cause_event_id="fixture-c32:open:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    event = EventContext("fixture-c32", OWNER, STAMP, policy.source.digest)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    entered = _append(
        event,
        state,
        raw,
        [
            ("core.attempt.started", attempt, "open"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
    )
    opened, clock_record = entered.records
    wire = loads(clock_record)
    wire["data"]["from"] = None
    advance_planning(event_path, raw + opened + b"\n" + dumps(wire).encode() + b"\n")
    return anchor, binding


def overrun_activity(request):
    producer = ProducerRef(
        id="fixture.engagement",
        version=1,
        measurement_contract="engaged-interval/v1",
        coverage_class="measured-engagement",
    )
    start = datetime.fromisoformat(STAMP)
    end = start + timedelta(seconds=4)
    return ingest_activity(
        producer,
        (
            ActivityObservation(
                source_id="c32-engaged",
                actor="fixture-agent",
                actor_kind="agent",
                session=request.session,
                attempt=request.attempt,
                generation=request.generation,
                binding=request.binding,
                observed_at=start,
                recorded_at=end,
                ended_at=end,
                evidence=("fixture-result",),
            ),
        ),
    ).records
