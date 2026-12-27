"""Carry declared legacy evidence into a new cutover without changing old receipts."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

import rfc8785
from pydantic import Field

from aitm_core.documents import canonicalize
from aitm_core.migration.bindings import _portable_bytes
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.lifecycle import (
    Digest,
    DocumentAcceptance,
    Estimate,
    LifecycleFact,
    Positive,
    RepositoryPath,
    Text,
)
from aitm_core.reviews.policy import ReviewPolicy, validate_review
from aitm_core.reviews.portable import (
    Original,
    PortableManifest,
    ReconstructedReview,
    _parse_record,
)
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant

PATH = ".aitm/migration-evidence.json"
PREFIX = "evidence-"


class Review(LifecycleFact):
    bundle: RepositoryPath
    artifact: RepositoryPath
    raw: Digest
    namespace: Text
    author: tuple[Text, Text]
    reviewer: tuple[Text, Text]


class Document(Review):
    canonical: Digest


class Record(LifecycleFact):
    story: Positive
    issue: Text
    header: Digest
    events: Digest


class Planning(Record):
    generation: Literal[1]
    design: Document
    plan: Document


class Delivery(Record):
    closed: Literal[True]
    disposition: Literal["delivered"]
    observation: Digest
    result: Review


class Selection(LifecycleFact):
    schema_version: Literal["aitm.migration-evidence/v1"] = Field(alias="schema")
    planning: Planning
    deliveries: tuple[Delivery, ...]


@dataclass(frozen=True)
class Evidence:
    delivery: str | None = None
    estimate: Estimate | None = None
    documents: tuple[tuple[DocumentAcceptance, bytes], ...] = ()


def _hash(raw):
    return sha256(raw).hexdigest()


def _review(ref, story, folder, files, policy):
    if not ref.bundle.startswith(folder) or not ref.artifact.startswith(folder):
        raise ValueError("review outside selected story and role")
    prefix = ref.bundle + "/"
    originals = {k[len(prefix) :]: v for k, v in files.items() if k.startswith(prefix)}
    name = "review-manifest.md"
    manifest = _parse_record(originals[name], PortableManifest, name)
    if (manifest.story, manifest.level, manifest.artifact_path) != (
        story,
        "xpr",
        ref.artifact,
    ):
        raise ValueError("review does not name selected artifact")
    turns = []
    raw, coverage = _portable_bytes(manifest, originals, turns=turns)
    if (
        coverage != "portable-turns-verified"
        or raw != files[ref.artifact]
        or _hash(raw) != ref.raw
    ):
        raise ValueError("incomplete or stale reviewed evidence")
    record = ReconstructedReview(
        manifest,
        turns[0].input_bytes,
        raw,
        tuple(turns),
        tuple(Original(k, v) for k, v in originals.items()),
    )
    identities = IdentityMapping(
        PATH,
        tuple(
            IdentityBinding(Participant(ref.namespace, s, p), s, p)
            for s, p in (ref.author, ref.reviewer)
        ),
    )
    validate_review(record, ReviewPolicy(("declared-manual",), identities))
    if "declared-manual" not in policy.assurances:
        raise ValueError("review assurance not permitted")
    return raw


def _document(record, role, folder, declaration, files, policy):
    ref = getattr(record, role)
    if getattr(policy, role) != ("xpr",):
        raise ValueError("unsupported document review requirements")
    raw = _review(ref, record.story, folder + role + "/", files, policy)
    path = folder + role + "/migrated.md"
    if path in files or raw.startswith(b"---") or not raw.strip():
        raise ValueError("expected plain Markdown and a free migration path")
    metadata = rfc8785.dumps(dict(schema="aitm.doc/v1", story=record.story, role=role))
    native = b"---\n" + metadata + b"\n---\n" + raw
    identity = canonicalize(native, DocumentSchema())
    if identity.canonical_sha256 != ref.canonical:
        raise ValueError("migration document differs from reconciled content")
    return DocumentAcceptance(
        role=role,
        path=path,
        canonical_version="aitm.authored-content/v1",
        canonical_digest=ref.canonical,
        raw_digest=identity.raw_sha256,
        review_refs=(
            ref.bundle + "/review-manifest.md",
            "original-body:sha256:" + ref.raw,
        ),
        levels=("xpr",),
        policy_digest=declaration.declaration_hash,
        source_planning_sha=declaration.expected_tip,
        plan_generation=record.generation,
    ), native


def _match(record, files, header, rows):
    folder = f".aitm/stories/{record.story // 100:03d}/{record.story}/"
    if (
        header.path != folder + "story.md"
        or header.raw_digest != record.header
        or header.fields.get("id") != record.story
        or header.fields.get("issue") != record.issue
        or _hash(files[folder + "events.jsonl"]) != record.events
        or any(
            r.event_type
            not in {
                "core.story.graduated",
                "core.state.entered",
                "core.estimate.set",
                "core.rank.set",
                "core.link.dependency-reconciled",
            }
            for r in rows
        )
        or not rows
        or rows[0].event_type != "core.story.graduated"
        or rows[0].data.get("issue") != record.issue
        or rows[-1].event_type != "core.state.entered"
        or rows[-1].data.get("state") != header.fields.get("state")
    ):
        raise ValueError("selected legacy identity or state disagrees with inventory")
    return folder


def reconcile(declaration, files, headers, events, blocked_by):
    """Only the committed deviation selects credit. A planning file alone cannot."""
    pins = [v for v in declaration.deviations if v.startswith(PREFIX)]
    if not pins:
        return {}
    raw = files.get(PATH)
    if not raw or pins != [PREFIX + _hash(raw)]:
        raise ValueError("missing or stale migration evidence index")
    selection = Selection.model_validate_json(raw)
    if rfc8785.dumps(selection.model_dump(mode="json", by_alias=True)) != raw:
        raise ValueError("expected canonical migration evidence")
    target = selection.planning
    n = target.story
    ids = [row.story for row in selection.deliveries]
    if (
        n in ids
        or len(set(ids)) != len(ids)
        or sorted(ids) != sorted(blocked_by.get(n, ()))
    ):
        raise ValueError("delivery selection must match the current prerequisites")
    policy = declaration.configuration.review.documents
    try:
        header = headers[n]
        rows = events[n]
        folder = _match(target, files, header, rows)
        estimates = [r.data for r in rows if r.event_type == "core.estimate.set"]
        if (
            len(estimates) != 1
            or estimates[0] != header.fields.get("estimate")
            or set(estimates[0]) != {"agent-hours", "size"}
        ):
            raise ValueError("legacy refinement disagrees with header")
        estimate = Estimate(
            phase="refine",
            basis="effort",
            agent_hours=estimates[0]["agent-hours"],
            size=estimates[0]["size"],
            priority=header.fields["priority"],
        )
        if estimate.agent_hours <= 0 or not estimate.size.strip():
            raise ValueError("incomplete legacy refinement")
        result = {
            n: Evidence(
                estimate=estimate,
                documents=tuple(
                    _document(target, role, folder, declaration, files, policy)
                    for role in ("design", "plan")
                ),
            )
        }
        for row in selection.deliveries:
            number = row.story
            history = events[number]
            folder = _match(row, files, headers[number], history)
            provenance = history[-1].provenance
            if (
                not isinstance(provenance, dict)
                or provenance.get("route") != "manual-bootstrap"
                or provenance.get("runtime_transition") is not False
            ):
                raise ValueError("unsupported terminal provenance")
            observation = dict(
                story=number,
                issue=row.issue,
                closed=row.closed,
                disposition=row.disposition,
                events=row.events,
                artifact=row.result.raw,
            )
            if row.observation != _hash(rfc8785.dumps(observation)):
                raise ValueError("delivery observation disagrees with selected record")
            _review(row.result, number, folder + "plan/", files, policy)
            result[number] = Evidence(
                delivery=f"Imported historical delivery from {row.result.bundle}, observation sha256:{row.observation}"
            )
        return result
    except KeyError as exc:
        raise ValueError("missing selected migration evidence") from exc
