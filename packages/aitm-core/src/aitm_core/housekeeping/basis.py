"""Bind accepted evidence to one traversal, before terminal publication."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256

from aitm_core.housekeeping.model import Observation, Scope, Target, Value
from aitm_core.housekeeping.operations import digest, root
from aitm_core.metrics.intervals import epoch_ms
from aitm_core.models.events import validate_envelope
from aitm_core.providers.housekeeping import Hold
from aitm_core.relationships import read_graph


@dataclass(frozen=True)
class Basis:
    scope: Scope
    accepted: Mapping[str, Value]


def authored(scope, retro):
    items = {}
    for line in retro.content.decode().splitlines():
        label, sep, value = line.partition(":")
        if sep and label in ("Date", "Cycle", "Outcome", "Evidence", "Gaps", "Lessons"):
            if label in items:
                raise Hold("ambiguous retrospective section")
            items[label] = value.strip()
    if items.get("Cycle") != scope.cycle:
        raise Hold(f"retrospective requires Cycle: {scope.cycle}")
    return {
        "retrospective": tuple(
            items.get(label, "")
            for label in ("Date", "Cycle", "Outcome", "Evidence", "Gaps", "Lessons")
        ),
        "signoff": (
            (retro.by.session, "approved", scope.story, scope.cycle, scope.revision),
        ),
    }


def _dependencies(graph, story, outcome):
    def active(n):
        if n == story:
            return outcome == "reopened"
        return not graph.stories[n].workflow_state.terminal

    rows = []
    for n in (story, *graph.stories[story].relationships.blocking):
        declared = graph.stories[n].relationships.blocked_by
        rows.append((n, declared, tuple(k for k in declared if active(k)), ()))
    return tuple(rows)


def _timing(events, scope):
    pauses = []
    pause = None
    for event in events:
        if event.type == "core.attempt.clock.changed":
            at = epoch_ms(datetime.fromisoformat(event.ts))
            if event.data.get("to") == "paused":
                pause = at
            elif pause is not None:
                pauses.append((pause, at))
                pause = None
    if pause is not None:
        pauses.append((pause, scope.cutoff))
    return (
        scope.story,
        scope.cycle,
        ((scope.start, scope.cutoff),),
        tuple(pauses),
        False,
        (),
        True,
    )


def local_basis(request, journal):
    life, raw = request.life, request.raw
    story = life.story_id
    events = [validate_envelope(line) for line in raw.splitlines(keepends=True)]
    start = max(
        (
            i
            for i, e in enumerate(events)
            if e.type == "core.state.changed" and e.data["edge"]["kind"] == "reopen"
        ),
        default=0,
    )
    events = events[start:]
    cycle = str(events[0].sequence)
    selected = {name.split(".")[-1] for _, name in request.slots}
    graph = None
    if selected.intersection(
        {"update-blocked", "verify-child-housekeeping", "verify-readback"}
    ):
        graph = read_graph(request.installation.repository, journal.snapshot)
    estimate = life.estimates.get("refine")
    accepted = {}
    if estimate:
        accepted.update(
            size=estimate.size,
            sizes=("XS", "S", "M", "L", "XL", "XXL"),
            estimate=(
                estimate.agent_hours,
                "agent-hours",
                "implementation",
                estimate.basis,
                digest(estimate.model_dump(mode="json")),
            ),
        )
    at = epoch_ms(datetime.now(UTC))
    prior = journal.read(f"{root(story)}/intents/{digest(request.operation)}.json")
    if prior:
        at = json.loads(prior)["cutoff"]
    delivered = next(
        (e for e in reversed(events) if e.type == "core.delivery.verified"), None
    )
    if delivered:
        at = epoch_ms(datetime.fromisoformat(delivered.ts))
    begin = next(
        (
            e
            for e in events
            if e.type == "core.state.changed"
            and e.data["to"]["state_id"] in ("plan", "dev")
        ),
        events[0],
    )
    proof = request.proof
    revision = proof.result.commit if proof and proof.result else request.revision
    scope = Scope(
        request.installation.store.store_uuid,
        request.installation.code_repository,
        story,
        "local",
        life.graduation.issue,
        cycle,
        request.generation,
        revision,
        digest({str(n): p.relationships.model_dump() for n, p in graph.stories.items()})
        if graph
        else "unused",
        request.policy,
        request.profile.source.digest,
        digest(
            (
                sha256(raw).hexdigest(),
                revision,
                request.retro.digest if request.retro else None,
            )
        ),
        epoch_ms(datetime.fromisoformat(begin.ts)),
        at,
        request.outcome,
        "local",
        life.kind,
    )
    observed = {}

    def retain(field, value):
        observed[Target(scope.repo, story, field)] = Observation(value, digest(value))

    for field in ("size", "estimate"):
        if field in accepted:
            retain(field, accepted[field])
    if (
        proof
        or request.aggregate
        or request.outcome in ("duplicate", "abandoned", "superseded")
    ):
        accepted.update(
            {
                "ledger": (),
                "pr-free": "qualified local delivery or explicit non-delivery",
            }
        )
        retain("merged", ())
    if request.retro:
        retro = request.retro
        if "verify-retrospective" in selected:
            record = authored(scope, retro)["retrospective"]
            accepted["retrospective"] = record
            retain("retrospective", record)
        accepted["signers"] = (request.owner.actor.session,)
        retain("signoff", ((retro.by.session, "approved", story, cycle, revision),))
        # Offline installations may explicitly attest no priced usage is available.
        if (
            "Usage: unknown (exclude from training)"
            in retro.content.decode().splitlines()
        ):
            actor = retro.by.session
            row = ((actor, str(story), None, None, None, "unpriced", at),)
            accepted.update(
                {
                    "agent-cost": row,
                    "charges": (),
                    "series": ("billed", "USD", 2),
                    "exceptions": (
                        ("cost", "offline usage unavailable"),
                        ("agent-cost", "offline usage unavailable"),
                    ),
                }
            )
            retain("agent-cost", row)
    accepted["options"] = tuple(
        (k, k)
        for k in ("delivered", "duplicate", "abandoned", "superseded", "unverified")
    )
    accepted["timing"] = _timing(events, scope)
    accepted["readback"] = (
        "size",
        "estimate",
        "actual",
        "actual-coverage",
        "cost",
        "linked-pr",
        "blocked",
        "disposition",
    )
    if graph:
        accepted["dependencies"] = _dependencies(graph, story, scope.outcome)
    if "verify-child-housekeeping" in selected:
        from .routes import child_records

        children = life.relationships.children if life.kind == "epic" else ()
        proofs, current = child_records(
            graph, children, journal, request.profile, request.policy
        )
        accepted.update({"children": children, "child-proofs": proofs})
        retain("child-housekeeping", current)
    return Basis(scope, accepted), observed
