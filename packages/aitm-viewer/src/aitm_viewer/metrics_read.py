"""Read an operator-pinned, sealed Core export independently of the v1 index."""

import json
from hashlib import sha256
from pathlib import Path
from typing import Literal

import rfc8785
from aitm_core.metrics.codec import TrustedPin, decode
from aitm_core.metrics.contract import Basis, Digest, Nat, Record, Ref, Story, Unit
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from pydantic import Field


class Authority(TrustedPin):
    commit: str = Field(pattern=r"^[a-f0-9]{40}(?:[a-f0-9]{24})?$")
    planning_tree: str = Field(pattern=r"^[a-f0-9]{40}(?:[a-f0-9]{24})?$")
    manifest: Digest
    cutoff_ms: Nat
    grants: tuple[Ref, ...] = ()
    estimate_basis: Literal["agent_hours", "delivery_hours", "unknown"] = "unknown"


class Disposition(Record):
    basis: Basis
    decision: Literal["verified", "accept_gap"]
    recovery: Literal["recover_journal", "recover_provider"]
    reasons: tuple[Ref, ...]
    owner: Ref


class Manifest(Record, extra="ignore"):
    project: Ref
    root: Story
    story: Story
    pricing: Digest | None
    usage_cutoff: Nat
    intervals: dict[str, tuple[tuple[Nat, Nat], ...]]
    dispositions: tuple[Disposition, ...]


LANES = set(
    "actual closed_gap cycles gross parked user_only backlog ready owner_block engaged_wall in_flight ci tool review validation board post_merge".split()
)
ACTORS = {"engagement", "idle", "unclassified", "occupancy"}
REASONS = set(
    """
missing_assignment missing_checkpoint stale_checkpoint missing_evidence unobserved
clock_uncertain incomplete_activity incomplete_pair invalid_grant outside_cycle
parking_conflict assignment_mismatch scope_mismatch revision_mismatch missing_actor
missing_boundary missing_consumers missing_invocation unsupported_usage incompatible_price
exclusive_conflict unallocated_shared unresolved_attribution unverified_attribution
assignment_conflict outside_occupancy ambiguous_boundary revision_crossing
receipt_conflict invocation_mismatch unauthorized_amount unexpected_invocation
""".split()
) | {"missing_" + basis.value for basis in Basis}


def reasons(codes):
    return [code if code in REASONS else "other_gap" for code in codes]


def project(data, authority, raw, evidence):
    pin = Authority.model_validate_json(json.dumps(authority))
    if (data["commit"], data["tree"]) != (pin.commit, pin.planning_tree) or not any(
        s["id"] == pin.story for s in data["stories"]
    ):
        raise ValueError("unapproved snapshot")
    report = decode(
        raw, TrustedPin(**pin.model_dump(include=set(TrustedPin.model_fields)))
    )
    manifest = Manifest.model_validate_json(evidence)
    if (
        report.calculation != "metrics_v2"
        or (manifest.project, manifest.root, manifest.story, manifest.pricing)
        != (pin.project, pin.root, pin.story, report.pricing)
        or report.manifest != pin.manifest
        or sha256(evidence).hexdigest() != pin.manifest
        or rfc8785.dumps(json.loads(evidence)) != evidence
        or report.cutoff_ms != pin.cutoff_ms
        or manifest.usage_cutoff > pin.cutoff_ms
        or any(c.ack_ms is None for c in report.cycles)
        or any(
            m.cutoff_ms
            != (
                manifest.usage_cutoff
                if m.unit in {Unit.TOKENS, Unit.MONEY}
                else pin.cutoff_ms
            )
            for m in report.measures
        )
    ):
        raise ValueError("inconsistent metrics evidence")

    actors = {}
    grants = {}

    def alias(basis, subject):
        if basis == "approval":
            if subject in pin.grants:
                return subject
            return grants.setdefault(subject, f"Grant {len(grants) + 1}")
        return actors.setdefault(subject, f"Actor {len(actors) + 1}")

    intervals = {}
    for key, spans in manifest.intervals.items():
        name, _, subject = key.partition(":")
        if name in ACTORS | {"approval"} and subject:
            key = name + ":" + alias(name, subject)
        elif key not in LANES:
            continue
        for start, end in spans:
            if not start <= end <= pin.cutoff_ms or (
                name == "approval" and end not in {c.ack_ms for c in report.cycles}
            ):
                raise ValueError("invalid interval")
        if spans:
            intervals[key] = [list(pair) for pair in spans]

    measures = []
    for metric in report.measures:
        row = metric.model_dump(mode="json", exclude={"subject", "reasons"})
        if metric.subject:
            row["subject"] = alias(metric.basis, metric.subject)
        row["reasons"] = reasons(metric.reasons)
        measures.append(row)
    return dict(
        digest=pin.digest,
        manifest=pin.manifest,
        cutoff_ms=pin.cutoff_ms,
        pricing=report.pricing,
        predecessor=report.predecessor,
        estimate_basis=pin.estimate_basis,
        measures=measures,
        intervals=intervals,
        gaps=[
            dict(basis=d.basis.value, recovery=d.recovery, reasons=reasons(d.reasons))
            for d in manifest.dispositions
            if d.decision == "accept_gap"
        ],
    )


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("ambiguous authority")
    return fields


def _read(path: Path) -> bytes:
    content = STATE_FILESYSTEM.read_regular_nonsymlink(path)
    if content is None:
        raise ValueError("unavailable sidecar")
    return content


def attach(data: dict, path: Path):
    authority = json.loads(_read(path), object_pairs_hook=_unique_fields)
    projection = project(
        data,
        authority,
        _read(path.with_suffix(".json")),
        _read(path.with_suffix(".manifest.json")),
    )
    story = next(s for s in data["stories"] if s["id"] == authority["story"])
    story["timeline"] = projection
