"""Optional v2 callbacks, separate from the v1 delivery recorder.

Inject the session watcher's current selection and consent via selected.
The callback checks the exact private roster against the approved plan,
including generation at pickup and on restart. Never discover chats here.
"""

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID

from .metrics_capture import ACK, Observer, decode, digest, matches, require
from .metrics_journal import MetricsJournal
from .session import SessionStore


@dataclass(frozen=True)
class SessionSelection:
    """Pinned local watch_composer roster. The installation supplies live consent."""

    store: SessionStore
    plan: bytes
    sessions: dict[str, tuple[UUID, int]]
    enabled: Callable[[], bool]

    def __call__(self, plan):
        if self.plan != plan or self.enabled() is not True:
            return None
        scope = decode(plan, "PlanRevision")["scope"]
        with self.store._transaction() as db:
            for session, generation in self.sessions.values():
                row = db.execute(
                    "SELECT story,epic FROM session_selections WHERE session=?",
                    (str(session),),
                ).fetchone()
                if (
                    not row
                    or row[0] != scope["story"]
                    or (row[1] is not None and row[1] != scope["root"])
                    or self.store._selection_generation(db, session) != generation
                ):
                    return None
        return {k: str(v[0]) for k, v in self.sessions.items()}


@dataclass(frozen=True)
class MetricsHost:
    journal: MetricsJournal
    observer: Observer | None
    selected: Callable[[bytes], dict[str, str] | None]

    def accept(self, plan, roster, occurrence, boundary):
        """Call before research or delegation. Only stored releases dispatch."""
        if not roster or self.selected(plan) != roster:
            return "disabled"
        if not self.journal.bind(plan, roster, boundary):
            return "switch_gap"
        return self._observe(plan, occurrence, "pickup", boundary)

    def capture(self, plan, occurrence):
        """Observe an explicit boundary or recover the original receipt by key."""
        return self._observe(plan, occurrence, None, None)

    def dispatch(self, plan, occurrence, forward):
        """Like delivery_capture.dispatch_gate, commit before the first send."""
        result = self._observe(plan, occurrence, "notification", None)
        if result == "stored":
            forward()
        return result

    def _observe(self, plan, occurrence, kind, boundary):
        if not self.journal.registered(plan, self.selected(plan)):
            return "disabled"
        if not self.observer:
            return "observer_gap"
        try:
            raw = self.observer.observe(plan, occurrence)
        except OSError:
            return "observer_gap"
        if raw is None:
            return "missing_pickup" if kind == "pickup" else "observer_gap"
        try:
            f = decode(raw, "Fact")
            require(
                matches(f, decode(plan, "PlanRevision"))
                and occurrence == f["occurrence"]
            )
            require(kind is None or kind == f["kind"])
            require(
                boundary is None
                or (
                    boundary == f["at_ms"]
                    and f["scope"] == decode(plan, "PlanRevision")["scope"]
                )
            )
        except ValueError:
            self.journal.hold(plan, "quarantined")
            return "quarantined"
        return self.journal.append(raw)

    def gaps(self, plan):
        """Reconcile the durable prefix with independently read terminal heads."""
        roster = self.selected(plan)
        if not roster:
            return ("disabled",)
        p = decode(plan, "PlanRevision")
        gaps = self.journal.reasons(plan)
        if not self.journal.registered(plan, roster):
            return tuple(
                sorted(gaps | {"missing_pickup", "missing_ack", "missing_flush"})
            )
        kinds = set()
        for producer in p["producers"]:
            rows = self.journal.read(plan, producer, 0)
            kinds.update(
                f["kind"]
                for raw in rows
                if (f := decode(raw, "Fact"))["scope"] == p["scope"]
            )
            try:
                expected, live = self.journal.terminal_pin(plan, producer)
                terminal = (
                    self.observer.terminal(plan, producer) if self.observer else None
                )
                if not live or not terminal:
                    gaps.add("missing_flush")
                if not expected:
                    continue
                check = decode(expected, "Checkpoint")
                require(
                    (not terminal or expected == terminal)
                    and matches(check, p)
                    and check["scope"] == p["scope"]
                )
                if check["sequence"] > len(rows):
                    gaps.add(f"{producer}_{len(rows) + 1}_{check['sequence']}")
                    continue
                require(
                    rows
                    and check["sequence"] == len(rows)
                    and check["head"] == digest(rows[-1])
                    and check["cutoff_ms"] >= decode(rows[-1], "Fact")["at_ms"]
                )
            except OSError:
                gaps.add("missing_flush")
            except ValueError:
                self.journal.hold(plan, "checkpoint_conflict")
                gaps.add("checkpoint_conflict")
        if "pickup" not in kinds:
            gaps.add("missing_pickup")
        if not kinds & ACK:
            gaps.add("missing_ack")
        return tuple(sorted(gaps))
