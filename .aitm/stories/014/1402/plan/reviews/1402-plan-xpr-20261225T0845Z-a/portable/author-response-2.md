---
story: 1402
level: "xpr"
artifact_path: ".aitm/stories/014/1402/plan/rerun.md"
schema: "aitm.review-response/v0"
role: "author"
round: 2
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1402"
artifact_digest: "sha256:abc0ff4ba89d59766b1e8b408714ff7f9834acf111564e6457734157f152eb43"
answered_finding_ids: ["F3"]
patch: "patch-002.diff"
---
Codex acknowledges F1 and F2 closure. F3 clarification added to SHA256 abc0ff4ba89d59766b1e8b408714ff7f9834acf111564e6457734157f152eb43. One consume for already correct contradicts the accepted design and #1449. Nothing is the shared object of both verbs. The design remains unchanged. Here is the actual #1449 acceptance evidence and implementation, for independent evaluation.

- Correct Backlog yielded zero consumes and zero sends. Version drift, duplicate fields, missing authority and a competing writer held with no effect.
- One Dev to Backlog SET persisted. The process exited 75 before returning the reply. A fresh process read the matching claim and independently observed Backlog with changed updatedAt and unchanged Owner. It published 8f0641902f1169ce626ac3572457afb3ca2cfcdd and observed the same record again. Replay left that tip unchanged. Total one claim, one SET and zero resends.
- This proof requires cooperative single-writer exclusion, authoritative current reads, durable claim storage and a non-retrying transport. It proves neither remote atomicity nor hosted qualification. It does not release Core pending work or advance the child.
"""Opt-in cooperative repair of one disposable child's Backlog Status."""

from collections.abc import Callable
from dataclasses import asdict, dataclass
from hashlib import sha256

from aitm_core.events import core_reducers, fold
from aitm_core.housekeeping.operations import encode
from aitm_core.models.events import validate_envelope
from aitm_core.providers.housekeeping import Hold
from aitm_core.providers.projection_recovery import Grant

from .host import Scope
from .project import SET
from .projection_reader import BacklogReader, Status, read_status
from .source import digest, positive


@dataclass(frozen=True)
class RepairGrant:
    scope: Scope
    grant: Grant
    viewer: int
    window: str
    events_sha256: str
    dev: str
    prior: Status


@dataclass(frozen=True)
class Publication:
    """Trusted Git reader returns the original or its sole evidence-only successor."""

    tip: str
    events: bytes
    parent: str | None = None
    evidence: bytes | None = None


def _require(ok):
    if not ok:
        raise Hold("Unverified Status repair")


def _native(pin: RepairGrant, raw: bytes) -> str:
    b = pin.grant.binding
    _require(sha256(raw).hexdigest() == pin.events_sha256)
    lines = raw.splitlines(keepends=True)
    first = validate_envelope(lines[0])
    life = fold(lines, core_reducers()).domains["lifecycle"]
    child = life.graduation
    state = child.initial_state
    parent, entry = child.source_id.split(":", 1)
    _require(
        first.type == "core.story.graduated"
        and first.story == b.issue
        and first.policy_digest == b.policy
        and first.operation_id == b.transaction
        and child.kind == "story"
        and child.source_kind == "plan-entry"
        and positive(child.parent)
        and child.parent != b.issue
        and str(child.parent) == parent
        and entry
        and digest(["plan-entry", child.parent, entry]) == b.source
        and child.issue == f"github:{b.repository}#{b.issue}"
        and child.source_intent == b.operation
        and child.delivery_target.repository == b.repository
        and child.delivery_target.ref == "refs/heads/trunk"
        and state.state_id == b.state == "backlog"
        and state.label == "Backlog"
        and state.revision == b.workflow
        and not state.terminal
        and not life.transitions
    )
    return pin.grant.option


@dataclass(frozen=True)
class StatusRepair:
    """Trusted operator ports. Never auto-register or retry the SET.

    load verifies current Git origin and any evidence-only successor. publish
    compares the original tip before append. exclusive independently checks
    current authorization for the full pin and absence of competing writers.
    The same durable ledger must cover all invocations and window renewals.
    """

    pin: RepairGrant
    reader: BacklogReader
    load: Callable[[RepairGrant], Publication]
    publish: Callable[[RepairGrant, bytes], None]
    writer: Callable[[], int]
    exclusive: Callable[[RepairGrant], bool]
    consume: Callable[[str, str], bool]
    lookup: Callable[[str], str | None]
    send: Callable[[dict], None]

    def _check(self, source):
        pin = self.pin
        actor = self.writer()
        _require(
            self.reader.scope == pin.scope
            and self.reader.viewer == pin.viewer
            and self.reader.grant == pin.grant
            and pin.window.strip()
            and positive(actor)
            and actor == pin.grant.actor
            and self.load(pin) == source
            and self.exclusive(pin) is True
            and self.reader.active(pin.grant)
        )

    def run(self) -> Status:
        try:
            return self._run()
        except Hold:
            raise
        except Exception:
            # Even a transport exception can follow a successful mutation.
            raise Hold("Status repair unavailable. Reconcile by observation.") from None

    def _run(self):
        pin = self.pin
        g = pin.grant
        b = g.binding
        source = self.load(pin)
        self._check(source)
        intended = _native(pin, source.events)
        original = Publication(b.publication, source.events)
        request = dict(
            query=SET,
            variables=dict(
                project=g.project,
                item=g.item,
                field=g.field,
                value=dict(singleSelectOptionId=intended),
            ),
        )
        key = "status:" + digest(
            [g.repository, b.issue, g.project, g.item, g.field, b.publication]
        )
        binding = digest(
            [
                "status-repair/v1",
                asdict(pin.scope),
                g.model_dump(mode="json"),
                pin.viewer,
                pin.window,
                pin.events_sha256,
                asdict(pin.prior),
                [pin.dev, "Dev"],
                [intended, "Backlog"],
                request,
            ]
        )
        claimed = self.lookup(key)
        prior = pin.prior
        change = prior.option == pin.dev
        _require(
            (prior.option, prior.name) in ((pin.dev, "Dev"), (intended, "Backlog"))
        )
        observed = read_status(self.reader, pin.dev)
        _require(observed.owner == prior.owner)
        if change and claimed is None:
            _require(source == original and observed == prior)
            _require(read_status(self.reader, pin.dev) == prior)
            self._check(original)
            _require(self.consume(key, binding) is True)
            _require(
                self.lookup(key) == binding
                and read_status(self.reader, pin.dev) == prior
            )
            self._check(original)
            self.send(request)
            observed = read_status(self.reader, pin.dev)
        elif change:
            _require(claimed == binding)
        else:
            _require(claimed is None and observed == prior)

        expected = binding if change else None
        _require(
            observed.option == intended
            and observed.owner == prior.owner
            and (not change or observed.version != prior.version)
            and self.lookup(key) == expected
        )
        self._check(source)

        evidence = encode(
            dict(
                key=key,
                binding=binding,
                claimed=change,
                before=asdict(prior),
                intended=intended,
                observed=asdict(observed),
            )
        )
        if source == original:
            self.publish(pin, evidence)
        final = self.load(pin)
        _require(
            final.parent == b.publication
            and final.tip != b.publication
            and final.tip
            and final.events == original.events
            and final.evidence == evidence
            and (source == original or final == source)
        )
        _require(
            read_status(self.reader, pin.dev) == observed
            and self.lookup(key) == expected
        )
        self._check(final)
        return observed
