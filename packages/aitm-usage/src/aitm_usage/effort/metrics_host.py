"""Optional v2 callbacks, separate from the v1 delivery recorder.

Inject the session watcher's current selection and consent via selected.
The callback checks the exact private roster against the approved plan,
including generation at pickup and on restart. Never discover chats here.
"""

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID

from .metrics_capture import (
    ACK,
    Observer,
    decode,
    digest,
    matches,
    require,
    selected_stories,
    validate,
)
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
        p = decode(plan, "PlanRevision")
        scope = p["scope"]
        eligible = selected_stories(scope)
        with self.store._transaction() as db:
            for session, generation in self.sessions.values():
                row = db.execute(
                    "SELECT story,epic FROM session_selections WHERE session=?",
                    (str(session),),
                ).fetchone()
                if (
                    not row
                    or row[0] not in eligible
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
        # A same-cycle revision is an acknowledged enrollment boundary,
        # never a second pickup. A None occurrence requests continuation.
        if occurrence is None:
            if not self.observer:
                return "observer_gap"
            return self.journal.admit(plan, roster, boundary, continuation=True)
        raw = self._lookup(plan, occurrence, "pickup", boundary)
        return self.journal.admit(
            plan, roster, boundary, continuation=False, observation=raw
        )

    def capture(self, plan, occurrence):
        """Observe an explicit boundary or recover the original receipt by key."""
        return self._observe(plan, occurrence, None, None)

    def dispatch(self, plan, occurrence, forward):
        """Commit before forwarding once. #1207 must reconcile uncertain sends
        (including a crash before forward) via Sender.lookup, never blind replay.
        """
        result = self._observe(plan, occurrence, "notification", None)
        if result == "stored":
            forward()
        return result

    def _observe(self, plan, occurrence, kind, boundary):
        if not self.journal.registered(plan, self.selected(plan)):
            return "disabled"
        raw = self._lookup(plan, occurrence, kind, boundary)
        return self.journal.append(raw) if isinstance(raw, bytes) else raw

    def _lookup(self, plan, occurrence, kind, boundary):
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
            if boundary is not None:
                validate(f, decode(plan, "PlanRevision"))
                require(
                    self.journal.authority.authorize(raw) is True
                    and f["sequence"] == 1
                    and f["previous"] is None
                )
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
        return raw

    def gaps(self, plan):
        """Reconcile the durable prefix with independently read terminal heads."""
        roster = self.selected(plan)
        if not roster:
            # Only expose the durable switch status. Never reopen the observer.
            if "switch_gap" in self.journal.reasons(plan):
                return ("disabled", "switch_gap")
            return ("disabled",)
        p = decode(plan, "PlanRevision")
        gaps = self.journal.reasons(plan)
        if not self.journal.registered(plan, roster):
            return tuple(
                sorted(gaps | {"missing_pickup", "missing_ack", "missing_flush"})
            )
        kinds = {}
        try:
            plans = self.journal.lineage(plan)
            for revision in plans:
                gaps.update(self.journal.reasons(revision))
                for producer in decode(revision, "PlanRevision")["producers"]:
                    rows = self.journal.read(revision, producer, 0)
                    self._flush(revision, producer, rows, gaps)
                    for raw in rows:
                        f = decode(raw, "Fact")
                        kinds.setdefault(f["scope"]["story"], set()).add(f["kind"])
        except (ValueError, OSError):
            return tuple(sorted(gaps | {"authority_gap"}))
        for story in selected_stories(p["scope"]):
            suffix = "" if story == p["scope"]["story"] else f"_{story}"
            observed = kinds.get(story, set())
            if "pickup" not in observed:
                gaps.add("missing_pickup" + suffix)
            if not observed & ACK:
                gaps.add("missing_ack" + suffix)
        return tuple(sorted(gaps))

    def _flush(self, plan, producer, rows, gaps):
        p = decode(plan, "PlanRevision")
        try:
            expected, live = self.journal.terminal_pin(plan, producer)
            terminal = self.observer.terminal(plan, producer) if self.observer else None
            if not live or not terminal:
                gaps.add("missing_flush")
            if not expected:
                return
            check = decode(expected, "Checkpoint")
            require(
                (not terminal or expected == terminal)
                and matches(check, p)
                and check["scope"] == p["scope"]
            )
            if check["sequence"] > len(rows):
                gaps.add(f"{producer}_{len(rows) + 1}_{check['sequence']}")
                return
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
