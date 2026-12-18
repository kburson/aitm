"""Compare independent readings. A match alone cannot confer authority."""

import json
import re
from dataclasses import asdict, dataclass, replace

from aitm_core.providers.housekeeping import Hold

from .model import Observation, Scope, Target
from .operations import digest, root
from .rules import identical


def compare(baseline, native, live, pending=None, *, stale=False, declaration=False):
    if stale:
        return "stale"
    if any(
        not isinstance(ob, Observation) or not ob.complete or not ob.version
        for ob in (native, live, *(() if baseline is None else (baseline,)))
    ):
        return "unavailable"
    if baseline is None:
        return (
            "initial"
            if identical(native.value, live.value)
            else ("declaration" if declaration else "conflict")
        )
    if declaration and not identical(native.value, live.value):
        return "declaration"
    if pending is not None and pending == live and identical(native.value, live.value):
        return "pending"
    if identical(native.value, live.value):
        return "agreement" if identical(native.value, baseline.value) else "unverified"
    if identical(native.value, baseline.value):
        return "external"
    if identical(live.value, baseline.value):
        return "native"
    return "conflict"


EDITABLE = {"priority", "rank"}
PROJECTED = EDITABLE | {
    "actual",
    "actual-coverage",
    "cost",
    "size",
    "estimate",
    "blocked",
    "disposition",
    "status",
}


@dataclass(frozen=True)
class Decision:
    scope: Scope
    target: Target
    baseline: Observation | None
    native: Observation
    live: Observation
    actor: str
    tip: str
    authorization: str
    observed_at: str
    dependents: tuple[int, ...] = ()

    stale: bool = False
    declaration: bool = False
    pending: Observation | None = None

    def classify(self):
        return compare(
            self.baseline,
            self.native,
            self.live,
            self.pending,
            stale=self.stale,
            declaration=self.declaration,
        )

    @property
    def key(self):
        return digest(asdict(self))

    def choices(self, *, enabled, frozen, valid, writable, verified_projection=False):
        permitted = ["defer"]
        if (
            enabled
            and not frozen
            and valid
            and self.classify() in ("external", "conflict", "native")
        ):
            if (
                writable
                and self.target.field in PROJECTED
                and (self.target.field in EDITABLE or verified_projection is True)
            ):
                permitted.append("restore")
            if self.target.field in EDITABLE:
                permitted.append("adopt")
        return tuple(permitted)

    def warning(self):
        field = self.target.field
        repair = {
            "size": "new sizing revision",
            "estimate": "new sizing revision",
            "blocked": "authorized graph edit",
            "membership": "administrative repair",
            "identity": "administrative repair",
        }.get(field, "source correction")
        return (
            f"#{self.target.story} {field} at {self.observed_at} outside confirmed AITM control. "
            f"Previous {self.baseline!r}, planning {self.native!r}, GitHub {self.live!r}. "
            f"Dependents {self.dependents}. Repair via {repair}. Decision {self.key}"
        )

    def record(self, journal, kind):
        if kind not in {"baseline", "pending", "decision"}:
            raise Hold("invalid evidence class")
        path = f"{root(self.target.story)}/drift/{kind}/{self.key}.json"
        prior = journal.read(path)
        from .operations import encode

        data = asdict(self)
        if prior is None:
            journal.put(self.scope, path, data, None)
        elif prior != encode(data):
            raise Hold("conflicting immutable drift receipt")


LABELS = {
    "restore": "Restore GitHub from planning",
    "adopt": "Update planning from GitHub",
    "defer": "Defer",
}


def preview(host, row):
    return row.choices(
        enabled=host.enabled and host.handoff(row) is True,
        frozen=host.frozen and getattr(host, "released", None) != row.key,
        valid=host.validate(row) is True,
        writable=host.writable(row) is True,
        verified_projection=host.projection_verified(row)
        if row.target.field in PROJECTED - EDITABLE
        and hasattr(host, "projection_verified")
        else False,
    )


def decide(host, row, choice):
    if (
        not row.actor
        or host.actor != row.actor
        or not row.tip
        or not row.authorization
        or row.target.authority != row.scope.repo
        or row.scope.story != row.target.story
        or host.refresh(row.target) != row
        or choice not in preview(host, row)
    ):
        raise Hold("unauthorized, stale or unsupported resolution")
    # The host atomically verifies the scoped authorization, pins and single-use key.
    # Deferrals under freeze are retained in external pending storage.
    host.claim(row, choice)
    if choice == "defer":
        return
    host.apply(row, choice)
    confirmed = host.verify(row, choice)
    if not (isinstance(confirmed, str) and re.fullmatch("[a-f0-9]{64}", confirmed)):
        raise Hold("reconciliation readback failed")
    return confirmed


@dataclass
class Operator:
    """Trusted session ports own durable authorization and the expected-tip transaction."""

    actor: str
    ports: object
    enabled: bool
    frozen: bool
    released: str | None = None

    def previous(self, row, key):
        if not re.fullmatch("[a-f0-9]{64}", key):
            raise Hold("invalid baseline key")
        path = f"{root(row.target.story)}/drift/baseline/{key}.json"
        raw = self.ports.journal.read(path)
        if not raw:
            raise Hold("unknown baseline")
        data = json.loads(raw)
        if (
            digest(data) != key
            or data["scope"] != asdict(row.scope)
            or data["target"] != asdict(row.target)
        ):
            raise Hold("foreign baseline")

        def freeze(value):
            return tuple(map(freeze, value)) if isinstance(value, list) else value

        live = Observation(**data["live"])
        if (
            not live.complete
            or not live.version
            or not identical(live.value, data["native"]["value"])
        ):
            raise Hold("unverified baseline")
        return replace(live, value=freeze(live.value))

    def confirm_baseline(self, row):
        """Explicit authorized checkpoint. Audit and preview remain read-only."""
        if (
            not self.enabled
            or self.frozen
            or self.handoff(row) is not True
            or not row.authorization
            or not row.tip
            or not row.actor
            or row.actor != self.actor
            or row.target.authority != row.scope.repo
            or row.scope.story != row.target.story
            or self.validate(row) is not True
            or self.refresh(row.target) != row
            or row.classify() not in ("initial", "agreement")
            or not identical(row.native.value, row.live.value)
        ):
            raise Hold("cannot confirm common baseline")
        row.record(self.ports.journal, "baseline")
        return row.key

    def decision(self, key):
        return self.ports.load(key)

    def refresh(self, target):
        return self.ports.read(target)

    def release(self, row):
        if (
            not self.enabled
            or not self.frozen
            or self.actor != row.actor
            or self.ports.release_authorized(row) is not True
        ):
            raise Hold("scoped operator release required")
        self.released = row.key

    def handoff(self, row):
        return self.ports.verified_handoff(row)

    def validate(self, row):
        return self.ports.authorize(row)

    def projection_verified(self, row):
        verify = getattr(self.ports, "verified_source_correction", None)
        return callable(verify) and verify(row) is True

    def writable(self, row):
        return self.ports.writable(row)

    def claim(self, row, choice):
        if self.frozen and choice != "defer" and self.released != row.key:
            raise Hold("freeze in effect")
        if self.released == row.key:
            self.released = None
        self.ports.consume(row.key, self.actor, row.authorization, row.tip, choice)
        journal = (
            self.ports.external
            if self.frozen and choice == "defer"
            else self.ports.journal
        )
        row.record(journal, "decision")
        if choice == "defer":
            row.record(journal, "pending")
            self.ports.pending(row)

    def apply(self, row, choice):
        if choice == "restore":
            self.ports.coordinator(row, row.tip)
        elif choice == "adopt" and row.target.field in EDITABLE:
            self.ports.revision(row, row.tip)
        else:
            raise Hold("unsupported operation")

    def verify(self, row, choice):
        current = self.ports.confirm(row, choice)
        if (
            not isinstance(current, Decision)
            or current.target != row.target
            or current.scope != row.scope
            or current.stale
            or current.classify() != "agreement"
            or not identical(
                current.live.value,
                row.live.value if choice == "adopt" else row.native.value,
            )
        ):
            return False
        current.record(self.ports.journal, "baseline")
        return current.key
