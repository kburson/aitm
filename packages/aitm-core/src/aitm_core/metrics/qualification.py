"""Private, offline qualification. No product reducer or extension dependencies."""

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from hashlib import sha256
from itertools import pairwise
from typing import Literal, Protocol, get_args

import rfc8785

from .codec import TrustedPin, decode
from .contract import Currency, Cycle, DecimalText, Digest, Nat, Record, Ref, Story


class Span(Record):
    id: Ref
    kind: Literal[
        "assignment",
        "engagement",
        "idle",
        "parked",
        "owner",
        "ci",
        "tool",
        "review",
        "validation",
    ]
    start: Nat
    end: Nat | None
    story: Story
    actor: Ref | None = None


class Usage(Record):
    """One invocation, inclusive input and output. Rates per million in one pinned currency, cached/new excluding writes/write/output."""

    id: Ref
    input_tokens: Nat | None = None
    cached: Nat | None = None
    new: Nat | None = None
    cache_write: Nat | None = None
    output: Nat | None = None
    reasoning: Nat | None = None
    rates: tuple[DecimalText, DecimalText, DecimalText, DecimalText] | None = None
    reported: DecimalText | None = None
    billed: DecimalText | None = None

    def amounts(self):
        new = self.new
        if self.input_tokens is not None and self.cached is not None:
            computed = self.input_tokens - self.cached
            if computed < 0 or new not in (None, computed):
                raise ValueError("quantity_conflict")
            new = computed
        for part, whole in (
            (self.cache_write, new),
            (self.reasoning, self.output),
            (new, self.input_tokens),
        ):
            if part is not None and whole is not None and part > whole:
                raise ValueError("quantity_conflict")
        estimate = None
        total = (
            self.input_tokens + self.output
            if self.input_tokens is not None and self.output is not None
            else None
        )
        if None not in (self.cached, new, self.output):
            total = self.cached + new + self.output
            if self.rates and self.cache_write is not None:
                counts = (
                    self.cached,
                    new - self.cache_write,
                    self.cache_write,
                    self.output,
                )
                estimate = (
                    sum(n * Decimal(r) for n, r in zip(counts, self.rates, strict=True))
                    / 1000000
                )
        return dict(
            cached=self.cached,
            new=new,
            output=self.output,
            cache_write=self.cache_write,
            reasoning=self.reasoning,
            total=total,
            estimated=estimate,
            billed=self.billed,
            reported=self.reported,
        )


def _unique(rows):
    by_id = {}
    for row in rows:
        if by_id.setdefault(row.id, row) != row:
            raise ValueError("receipt_conflict")
    return tuple(by_id.values())


def _windows(cycles):
    if not cycles or any(None in (c.pickup_ms, c.ack_ms) for c in cycles):
        raise ValueError("missing_boundary")
    if len({c.cycle for c in cycles}) != len(cycles) or any(
        a.ack_ms > b.pickup_ms for a, b in pairwise(cycles)
    ):
        raise ValueError("ambiguous_cycles")
    return [(c.pickup_ms, c.ack_ms) for c in cycles]


def _boundaries(windows, rows):
    points = {t for w in windows for t in w}
    for row in rows:
        if row.end is None:
            raise ValueError(
                "missing_release" if row.kind == "assignment" else "missing_boundary"
            )
        if row.start > row.end:
            raise ValueError("reversed")
        if row.kind in ("owner", "parked"):
            points.update(
                t for t in (row.start, row.end) if windows[0][0] <= t <= windows[-1][1]
            )
            continue
        if not any(a <= row.start <= row.end <= b for a, b in windows):
            raise ValueError("outside_cycle")
        if row.kind in ("assignment", "engagement", "idle") and not row.actor:
            raise ValueError("missing_actor")
        if row.kind in ("engagement", "idle") and not any(
            r.kind == "assignment"
            and (r.actor, r.story) == (row.actor, row.story)
            and r.start <= row.start <= row.end <= r.end
            for r in rows
            if r.end is not None
        ):
            raise ValueError("outside_assignment")
        points.update((row.start, row.end))
    return sorted(points)


def worksheet(cycles, spans, usage, *, story, shared_children=(), lanes=None):
    """Count elementary segments. Input is an independently checked subtree."""
    if lanes is None:
        lanes = {}

    def mark(key, a, b):
        lane = lanes.setdefault(key, [])
        if lane and lane[-1][1] == a:
            lane[-1][1] = b
        else:
            lane.append([a, b])

    rows = _unique(spans)
    windows = _windows(cycles)
    points = _boundaries(windows, rows)
    lanes["cycles"] = [list(w) for w in windows]
    mark("gross", points[0], points[-1])
    out = dict(
        gross=points[-1] - points[0], closed_gap=0, parked=0, user_only=0, actual=0
    )
    assignments = {r.actor for r in rows if r.kind == "assignment"}
    workers = {r.actor for r in rows if r.kind == "engagement"}
    out.update({f"effort:{actor}": 0 for actor in workers})
    out.update({f"child:{child}": None for child in shared_children})
    occupied = idle = effort = wall = 0
    for a, b in pairwise(points):
        dt = b - a
        if not any(start <= a < end for start, end in windows):
            mark("closed_gap", a, b)
            out["closed_gap"] += dt
            continue
        here = [r for r in rows if r.start <= a < r.end]
        assigned, active, waiting = (
            {r.actor for r in here if r.kind == kind}
            for kind in ("assignment", "engagement", "idle")
        )
        for kind in ("ci", "review", "tool", "validation"):
            if any(r.kind == kind for r in here):
                mark(kind, a, b)
                if kind != "validation":
                    out[kind] = out.get(kind, 0) + dt
        for name, members in (
            ("occupancy", assigned),
            ("engagement", active),
            ("idle", waiting - active),
            ("unclassified", assigned - waiting - active),
        ):
            for actor in members:
                mark(f"{name}:{actor}", a, b)
        if active:
            mark("engaged_wall", a, b)
        occupied += dt * len(assigned)
        idle += dt * len(waiting - active)
        for actor in active:
            out[f"effort:{actor}"] += dt
        effort += dt * len(active)
        wall += dt * bool(active)
        flight = active or any(
            r.kind in ("tool", "review", "ci", "validation") for r in here
        )
        own = {r.kind for r in here if r.story == story}
        if "parked" in own:
            if flight:
                raise ValueError("parking_conflict")
            mark("parked", a, b)
            out["parked"] += dt
        elif "owner" in own and not flight:
            mark("user_only", a, b)
            out["user_only"] += dt
        else:
            mark("actual", a, b)
            out["actual"] += dt
    with localcontext(Context(prec=96, rounding=ROUND_HALF_EVEN)):
        ratio = None
        if workers and out["actual"]:
            ratio = (Decimal(effort) / out["actual"]).quantize(Decimal("1e-18"))
        out.update(
            occupancy=occupied if assignments else None,
            idle=idle if assignments else None,
            unclassified=occupied - idle - effort if assignments else None,
            effort=effort if workers else None,
            engaged_wall=wall if workers else None,
            overlap=effort - wall if workers else None,
            concurrency=ratio,
        )
        amounts = [u.amounts() for u in _unique(usage)]
        for key in (
            "cached",
            "new",
            "output",
            "cache_write",
            "reasoning",
            "total",
            "estimated",
            "reported",
            "billed",
        ):
            parts = [x[key] for x in amounts]
            out[key] = sum(map(Decimal, parts)) if parts and None not in parts else None
    return out


class Evidence(Record):
    cycles: tuple[Cycle, ...]
    spans: tuple[Span, ...]
    usage: tuple[Usage, ...]

    def digest(self):
        unique = self.model_copy(
            update=dict(spans=_unique(self.spans), usage=_unique(self.usage))
        )
        return sha256(rfc8785.dumps(unique.model_dump(mode="json"))).hexdigest()


class Observations(Record):
    """Trusted local registration and independently pinned receipt inventory.

    Actors ordered by viewer alias. stories is the measured subtree, story first.
    Report and receipt pins must be obtained independently of both displays.
    """

    run: Ref
    origin: Literal["controlled", "historical", "live"]
    observer: Ref | None
    precision_ms: Nat
    ordered: bool
    pin: TrustedPin
    manifest: Digest
    cutoff_ms: Nat
    usage_cutoff: Nat
    actors: tuple[Ref, ...]
    stories: tuple[Story, ...]
    currency: Currency
    receipt_digest: Digest
    evidence: Evidence
    pricing: Digest | None = None
    shared_children: tuple[Story, ...] = ()


type Scenario = Literal["sequential", "isolated_parallel", "shared_batch"]
type Control = Literal[
    "concurrent_approval",
    "ci_delay",
    "independent_review",
    "interruption",
    "post_merge_retry",
]


class Registration(Record):
    """Verified enrollment joined by the trusted host to post-run evidence."""

    run: Ref
    registered_ms: Nat
    scenario: Scenario
    assignments: tuple[tuple[Ref, Ref, Story], ...]
    case_digest: Digest
    scenario_receipt: Digest
    controls: tuple[tuple[Control, Digest], ...]
    suite_receipt: Digest
    isolation: Digest | None = None
    handoff: Digest | None = None


class Authority(Protocol):
    def verified(self, run: str) -> Registration | None:
        """Only return independently authenticated live evidence.

        Require pre-pickup authority, observer, scope, actor roster and routes.
        Bind the terminal inventory and both fresh readbacks to case_digest.
        Verify scenario receipts (including isolated workspaces and dependency
        handoff for parallel), each external control receipt and the prior
        passing F matrix, replay and negative controls for this build.
        Never accept a self-supplied registration or a historical replay.
        """
        ...


def case_digest(observations, report, board, viewer):
    """Bind exact typed readbacks, source bytes and the full observer record."""
    fields = {
        k: ["decimal", str(v)] if type(v) is Decimal else ["text", v]
        for k, v in board.items()
    }
    data = dict(
        observations=observations.model_dump(mode="json"),
        report=sha256(report).hexdigest(),
        board=fields,
        viewer=viewer,
    )
    return sha256(rfc8785.dumps(data)).hexdigest()


def _verify(authority, o, report, board, viewer, values, reasons):
    if authority is None:
        reasons.append("missing_authority")
        return None
    try:
        reg = Registration.model_validate(authority.verified(o.run))
        digest = case_digest(o, report, board, viewer)
    except (ValueError, TypeError, OSError):
        reasons.append("authority_unavailable")
        return None
    if reg.run != o.run or reg.case_digest != digest:
        reasons.append("unauthorized_evidence")
    if reg.registered_ms >= o.evidence.cycles[0].pickup_ms:
        reasons.append("late_registration")
    spans = _unique(o.evidence.spans)
    assignments = tuple(
        (r.id, r.actor, r.story) for r in spans if r.kind == "assignment"
    )
    if (
        sorted(assignments) != sorted(reg.assignments)
        or not o.evidence.usage
        or all(values[key] is None for key in ("new", "cached", "output", "total"))
    ):
        reasons.append("inventory_gap")
    if reg.scenario == "isolated_parallel":
        if not values["overlap"]:
            reasons.append("no_parallel_work")
        if not reg.isolation or not reg.handoff or reg.handoff == reg.isolation:
            reasons.append("missing_isolation_or_handoff")
    if reg.scenario == "sequential" and values["overlap"]:
        reasons.append("unexpected_parallel_work")
    if reg.scenario == "shared_batch" and len(set(o.shared_children)) < 2:
        reasons.append("no_shared_batch")
    for key, _ in reg.controls:
        if (
            key == "ci_delay"
            and not values.get("ci")
            or key == "independent_review"
            and not values.get("review")
        ):
            reasons.append("missing_control_span")
        if key == "concurrent_approval" and not any(
            max(block.start, work.start) < min(block.end, work.end)
            for block in spans
            if block.kind == "owner" and block.story == o.pin.story
            for work in spans
            if work.kind == "engagement"
        ):
            reasons.append("no_concurrent_approval")
    return reg


@dataclass(frozen=True)
class Verdict:
    run: str
    verdict: str
    reasons: tuple[str, ...]
    pins: dict[str, str]
    deltas: dict[str, Decimal]
    unsupported: tuple[str, ...]
    live: Literal["PASS", "HOLD"] = "HOLD"
    registration: Registration | None = None


def _check_registration(o, report, reasons):
    if o.origin not in ("controlled", "live"):
        reasons.append("unqualified_origin")
    if not o.observer or o.precision_ms != 1 or not o.ordered:
        reasons.append("observer_gap")
    if o.evidence.digest() != o.receipt_digest:
        reasons.append("receipt_mismatch")
    if report.cycles != o.evidence.cycles:
        reasons.append("cycle_mismatch")
    if (report.manifest, report.cutoff_ms, report.pricing, report.calculation) != (
        o.manifest,
        o.cutoff_ms,
        o.pricing,
        "metrics_v2",
    ):
        reasons.append("report_mismatch")
    if o.usage_cutoff > o.cutoff_ms:
        reasons.append("usage_cutoff")
    actors = {r.actor for r in o.evidence.spans if r.kind == "assignment"}
    if not actors or actors != set(o.actors) or len(actors) != len(o.actors):
        reasons.append("actor_mismatch")
    if actors - {r.actor for r in o.evidence.spans if r.kind == "engagement"}:
        reasons.append("missing_engagement")
    subtree = {o.pin.story}
    for _ in report.scope.parents:
        subtree.update(
            child for child, parent in report.scope.parents if parent in subtree
        )
    if (
        not o.stories
        or o.stories[0] != o.pin.story
        or set(o.stories) != subtree
        or any(r.story not in subtree for r in o.evidence.spans)
        or not set(o.shared_children) <= subtree - {o.pin.story}
    ):
        reasons.append("scope_mismatch")


def _check_viewer(o, report, viewer, lanes, reasons):
    if any(
        viewer.get(k) != v
        for k, v in dict(
            digest=o.pin.digest,
            manifest=o.manifest,
            cutoff_ms=o.cutoff_ms,
            pricing=o.pricing,
            predecessor=report.predecessor,
        ).items()
    ):
        reasons.append("stale_viewer")
    aliases = {actor: f"Actor {i}" for i, actor in enumerate(o.actors, 1)}
    shown = viewer.get("measures")
    if not isinstance(shown, list) or len(shown) != len(report.measures):
        reasons.append("viewer_measure")
        return
    for m, row in zip(report.measures, shown, strict=True):
        expected = m.model_dump(mode="json", exclude={"subject", "reasons"})
        if m.subject in aliases:
            expected["subject"] = aliases[m.subject]
        if (
            any(
                row.get(k) != v or type(row.get(k)) is not type(v)
                for k, v in expected.items()
            )
            or (not m.subject and "subject" in row)
            or row.get("reasons") != list(m.reasons)
        ):
            reasons.append("viewer_measure")
            break
    expected = {}
    for k, v in lanes.items():
        name, _, actor = k.partition(":")
        expected[name + ":" + aliases.get(actor, "") if actor else name] = v
    watched = {
        "gross",
        "cycles",
        "actual",
        "closed_gap",
        "parked",
        "user_only",
        "engaged_wall",
        "engagement",
        "occupancy",
        "idle",
        "unclassified",
        "ci",
        "review",
        "tool",
        "validation",
    }
    observed = {
        k: v for k, v in viewer["intervals"].items() if k.partition(":")[0] in watched
    }
    if rfc8785.dumps(expected) != rfc8785.dumps(observed):
        reasons.append("viewer_intervals")


def _difference(name, want, got, reasons, deltas):
    if want is not None and got is not None:
        deltas[name] = Decimal(got) - Decimal(want)
        if deltas[name] == 0:
            return
    elif want is got:
        return
    reasons.append(name)


def _check_report(o, report, values, reasons, deltas):
    seen = set()
    for m in report.measures:
        key = m.basis.value
        if m.view != "inclusive":
            if (
                m.view == "descendant"
                and key == "effort"
                and o.shared_children
                and (m.verified is not None or m.observed is not None)
            ):
                reasons.append("unsupported_attribution")
            continue
        if m.subject:
            if key != "effort":
                continue
            key += ":" + m.subject
        if key not in values:
            if key.startswith("effort:"):
                reasons.append("unexpected_actor")
            if key in ("ci", "tool", "review") and (
                m.verified is not None or m.observed is not None
            ):
                reasons.append("report:" + key)
            continue
        cutoff = o.usage_cutoff if m.unit in ("tokens", "money") else o.cutoff_ms
        if (
            key in seen
            or m.cutoff_ms != cutoff
            or (m.currency and m.currency != o.currency)
        ):
            reasons.append("measure_mismatch")
        seen.add(key)
        if values[key] is None and m.coverage != "unknown":
            reasons.append("unsupported_claim")
        _difference("report:" + key, values[key], m.verified, reasons, deltas)
    for key in values.keys() - seen:
        if not key.startswith("child:"):
            reasons.append("missing:" + key)


def _check_board(o, board, values, reasons, deltas):
    if (
        board.get("Report revision") != o.pin.digest
        or board.get("Metrics state") != "current"
    ):
        reasons.append("stale_board")
    for field, key, label in (
        ("Actual", "actual", "delivery hours"),
        ("Agent Effort", "effort", "agent-hours"),
        ("Cost", "billed", "verified billed " + o.currency),
    ):
        want = values[key]
        if key == "billed":
            if o.usage_cutoff != o.cutoff_ms:
                want = None
        elif want is not None:
            want = (Decimal(want) / 3600000).quantize(Decimal(".0001"))
        if (
            board.get(field + " coverage")
            != ("complete" if want is not None else "unknown")
            or board.get(field + " basis") != label
        ):
            reasons.append("board_metadata")
        if field in board and (
            type(board[field]) is not Decimal or not board[field].is_finite()
        ):
            reasons.append("board_type")
            continue
        _difference("board:" + field, want, board.get(field), reasons, deltas)


def compare(
    observations: Observations,
    report: bytes,
    board: dict,
    viewer: dict,
    *,
    authority: Authority | None = None,
) -> Verdict:
    """Compare sealed bytes, fresh current() fields and project() timeline.

    Only qualify() can accept a whole suite. A label cannot authorize a run.
    """
    o = observations
    pins = dict(report=o.pin.digest, manifest=o.manifest, receipts=o.receipt_digest)
    reasons = []
    deltas = {}
    unsupported = ()
    try:
        decoded = decode(report, o.pin)
    except ValueError:
        return Verdict(o.run, "HOLD", ("invalid_report",), pins, {}, ())
    try:
        lanes = {}
        _check_registration(o, decoded, reasons)
        values = worksheet(
            o.evidence.cycles,
            o.evidence.spans,
            o.evidence.usage,
            story=o.pin.story,
            shared_children=o.shared_children,
            lanes=lanes,
        )
        unsupported = tuple(sorted(k for k, v in values.items() if v is None))
    except ValueError as exc:
        reasons.append(str(exc))
    else:
        try:
            with localcontext(Context(prec=96, rounding=ROUND_HALF_EVEN)):
                _check_report(o, decoded, values, reasons, deltas)
                _check_board(o, board, values, reasons, deltas)
                _check_viewer(o, decoded, viewer, lanes, reasons)
        except (AttributeError, TypeError, ValueError, KeyError, ArithmeticError):
            reasons.append("malformed_display")
    registration = None
    if o.origin == "live" and not reasons:
        registration = _verify(authority, o, report, board, viewer, values, reasons)
        if registration:
            pins.update(
                case=registration.case_digest,
                scenario=registration.scenario_receipt,
                suite=registration.suite_receipt,
            )
    return Verdict(
        o.run,
        "HOLD" if reasons else "PASS",
        tuple(sorted(set(reasons))),
        pins,
        deltas,
        unsupported,
        "PASS" if registration and not reasons else "HOLD",
        registration,
    )


@dataclass(frozen=True)
class Qualification:
    live: Literal["PASS", "HOLD"]
    cases: tuple[Verdict, ...]
    reasons: tuple[str, ...]


def qualify(cases, *, authority: Authority | None = None) -> Qualification:
    """Recheck original inputs. Caller-constructed verdicts are not evidence."""
    results = tuple(compare(*case, authority=authority) for case in cases)
    reasons = set()
    seen = set()
    scenarios = set()
    controls = set()
    suites = set()
    for result in results:
        reg = result.registration
        if result.live != "PASS" or reg is None:
            reasons.add("unqualified_case")
            continue
        evidence = [
            result.pins[key]
            for key in ("report", "manifest", "receipts", "scenario", "case")
        ]
        evidence.extend(pin for pin in (reg.isolation, reg.handoff) if pin)
        for pin in evidence:
            if pin in seen:
                reasons.add("reused_evidence")
            seen.add(pin)
        if result.run in seen:
            reasons.add("reused_run")
        seen.add(result.run)
        scenarios.add(reg.scenario)
        suites.add(reg.suite_receipt)
        for control, pin in reg.controls:
            if pin in seen:
                reasons.add("reused_control")
            seen.add(pin)
            controls.add(control)
    if len(suites) != 1 or suites & seen:
        reasons.add("unverified_suite")
    reasons.update(
        "missing_" + k for k in set(get_args(Scenario.__value__)) - scenarios
    )
    reasons.update("missing_" + k for k in set(get_args(Control.__value__)) - controls)
    return Qualification("HOLD" if reasons else "PASS", results, tuple(sorted(reasons)))
