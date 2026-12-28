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
from aitm_core.models.operations import story_event_path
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
    }


def _dependencies(graph, story, outcome, projection, scope):
    def live(n):
        if n not in graph.stories:
            raise Hold(f"historical dependency {n} lacks native delivery proof")
        return graph.stories[n]

    def active(n):
        if n == story:
            return outcome in ("open", "reopened")
        return not live(n).workflow_state.terminal

    rows = []
    for n in (story, *live(story).relationships.blocking):
        declared = live(n).relationships.blocked_by
        prior = projection.observe(scope, Target(scope.repo, n, "blocked")).value
        external = tuple(k for k in prior if k not in graph.stories)
        rows.append((n, declared, tuple(k for k in declared if active(k)), external))
    return tuple(rows)


def _timing(events, scope):
    pauses = []
    pause = None
    for event in events:
        if event.type == "core.attempt.clock.changed":
            at = epoch_ms(datetime.fromisoformat(event.data["observed_at"]))
            if at >= scope.cutoff:
                continue
            if event.data["to"] == "expansion-paused":
                if pause is not None:
                    raise Hold("ambiguous expansion pause")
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
    if (
        request.reversal
        or selected.intersection({"update-blocked", "verify-readback"})
        or (life.kind == "epic" and "verify-child-housekeeping" in selected)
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
    if request.prior_scope:
        at = request.prior_scope["cutoff"]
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

    def live_field(field):
        from aitm_core.events import core_reducers, fold

        raw = journal.read(story_event_path(story))
        current = fold(raw.splitlines(keepends=True), core_reducers()).domains[
            "lifecycle"
        ]
        row = current.estimates["refine"]
        value = (
            row.size
            if field == "size"
            else (
                row.agent_hours,
                "agent-hours",
                "implementation",
                row.basis,
                digest(row.model_dump(mode="json")),
            )
        )
        return Observation(value, sha256(raw).hexdigest())

    for field in ("size", "estimate"):
        if field in accepted:
            observed[Target(scope.repo, story, field)] = lambda field=field: live_field(
                field
            )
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

        def local_delivery():
            if (
                request.proof
                and request.proof.result
                and request.proof.result.commit != scope.revision
            ):
                raise Hold("delivery proof changed")
            return Observation((), digest((scope.revision, scope.outcome)))

        observed[Target(scope.repo, story, "merged")] = local_delivery
    retro = request.retro
    signer = request.owner.actor.session
    approval = request.approval
    if request.previous and selected.intersection(
        {
            "verify-retrospective",
            "verify-signoff",
            "verify-agent-cost",
            "update-cost",
            "verify-readback",
        }
    ):
        from aitm_core.signoff import RetroInput

        receipt = request.previous
        content = journal.read(receipt.retro)
        if not content or sha256(content).hexdigest() != receipt.retro_digest:
            raise Hold("prior retrospective changed")
        signer = receipt.author.session
        retro = RetroInput(
            story=story,
            path=receipt.retro,
            content=content,
            by=receipt.author,
            confidence=receipt.confidence,
            advisory_unverified=receipt.disposition == "unverified",
        )
        # The original receipt and author were authenticated by the terminal checkpoint.
        approval = Observation(
            (signer, story, cycle, revision, scope.evidence), receipt.operation
        )
    if retro:
        if "verify-retrospective" in selected:
            record = authored(scope, retro)["retrospective"]
            accepted["retrospective"] = record

            def current_retro():
                raw = journal.read(retro.path)
                if raw is not None and raw != retro.content:
                    raise Hold("conflicting retrospective")
                return Observation(
                    authored(scope, retro)["retrospective"], retro.digest
                )

            observed[Target(scope.repo, story, "retrospective")] = current_retro
        accepted["closure-session"] = signer
        if approval:
            observed[Target(scope.repo, story, "signoff")] = approval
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

            def usage():
                if (
                    retro.content.decode()
                    .splitlines()
                    .count("Usage: unknown (exclude from training)")
                    != 1
                ):
                    raise Hold("ambiguous offline usage attestation")
                return Observation(
                    (
                        (
                            signer,
                            str(story),
                            None,
                            None,
                            None,
                            "unpriced",
                            scope.cutoff,
                        ),
                    ),
                    retro.digest,
                )

            observed[Target(scope.repo, story, "agent-cost")] = usage
    accepted["options"] = tuple(
        (k, k)
        for k in ("delivered", "duplicate", "abandoned", "superseded", "unverified")
    )
    if selected.intersection(
        {"update-actual", "update-actual-coverage", "verify-readback"}
    ):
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
        from aitm_core.providers.local import LocalProjection

        accepted["dependencies"] = _dependencies(
            graph,
            story,
            "reopened"
            if request.previous and "update-blocked" in selected
            else scope.outcome,
            LocalProjection(journal, {}),
            scope,
        )
    if "verify-child-housekeeping" in selected:
        from .routes import child_records

        children = life.relationships.children if life.kind == "epic" else ()
        proofs, current = child_records(
            graph, children, journal, request.profile, request.policy
        )
        accepted.update({"children": children, "child-proofs": proofs})
        retain("child-housekeeping", current)
    return Basis(scope, accepted), observed
