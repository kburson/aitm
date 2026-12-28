"""Pinned migration evidence for read-only historical relationships."""

from hashlib import sha256

import rfc8785

from aitm_core.models.lifecycle import (
    Digest,
    LifecycleFact,
    Positive,
    Relationships,
    StoryKind,
)
from aitm_core.models.operations import story_scope

PATH = ".aitm/migration/legacy-input/history.json"
PREFIX = "read-only-"
APPROVAL = "aitm-history-approval.json"


class HistoricalRecord(LifecycleFact):
    story: Positive
    kind: StoryKind
    links: Relationships
    header: Digest
    events: Digest


class Historical(LifecycleFact):
    records: tuple[HistoricalRecord, ...]
    parents: tuple[tuple[Positive, Positive], ...]

    def encoded(self):
        return rfc8785.dumps(self.model_dump(mode="json"))

    @property
    def pin(self):
        return PREFIX + sha256(self.encoded()).hexdigest()

    @classmethod
    def load(cls, raw, deviations, approved):
        data = cls.model_validate_json(raw)
        if (
            not data.records
            or data.pin != approved
            or data.encoded() != raw
            or [x for x in deviations if x.startswith(PREFIX)] != [data.pin]
        ):
            raise ValueError("historical evidence disagrees with declaration")
        return data

    def check_path(self, path):
        if story_scope(path) in {r.story for r in self.records}:
            raise ValueError("immutable historical identity")


def historical_overlay(*, kinds, links, terminals, inputs, deviations, approved):
    records = []
    for n, (path, rows) in sorted(terminals.items()):
        witness = (
            "core.spike.acceptance.recorded"
            if kinds[n] == "spike"
            else "core.delivery.recorded"
        )
        if [e.event_type for e in rows] != [
            "core.epic-supplement.recorded",
            witness,
            "core.evidence.recorded",
        ] or any(
            not isinstance(e.provenance, dict)
            or e.provenance.get("route") != "manual-bootstrap"
            or e.provenance.get("runtime_transition") is not False
            for e in rows
        ):
            raise ValueError("unproved historical witness")
        events = path.removesuffix("story.md") + "events.jsonl"
        records.append(
            HistoricalRecord(
                story=n,
                kind=kinds[n],
                links=links[n],
                header=sha256(inputs[path]).hexdigest(),
                events=sha256(inputs[events]).hexdigest(),
            )
        )
    pairs = tuple(
        sorted(
            (n, r.parent)
            for n, r in links.items()
            if r.parent is not None and kinds[r.parent] != "epic"
        )
    )
    data = Historical(records=tuple(records), parents=pairs)
    return Historical.load(data.encoded(), deviations, approved)


def verify_approval(
    repo, revision, tip, declaration, workflow, deviations, code_ref=None
):
    """Resolve the separate approval on the declaration's first code parent."""
    from aitm_core.config import _committed_file, require_config
    from aitm_core.migration.prepare import _configuration

    pins = [s for s in deviations if isinstance(s, str) and s.startswith(PREFIX)]
    if len(pins) != 1 or revision == tip:
        raise ValueError("expected one historical approval on distinct code history")
    parents = repo.commit_header_parents(revision)
    if not parents or parents[0] == tip:
        raise ValueError("missing prior code approval")
    before = repo.commit_tree_oid(parents[0])
    current = repo.commit_tree_oid(revision)
    prior = _configuration(require_config(repo, before).content).store.legacy_root
    if prior and any(s.startswith(PREFIX) for s in prior.allowed_deviations):
        raise ValueError("historical approval must precede the opt-in")
    policy = require_config(repo, current)
    config = _configuration(policy.content)
    store = config.store
    legacy = store.legacy_root
    default = "refs/heads/" + store.trunk
    # Hosted refresh validates against a private cache ref. The original
    # declaration names its source branch, never that local cache.
    if code_ref is not None and code_ref.startswith("refs/aitm/policy/"):
        from aitm_core.migration.prepare import adoption_installation

        installed = adoption_installation(repo)
        if (
            installed is None
            or code_ref != installed.validated_code_ref
            or installed.code_remote_ref != default
        ):
            raise ValueError("historical approval scope mismatch")
        code_ref = installed.code_remote_ref
    if (
        legacy is None
        or legacy.approved_tip != tip
        or legacy.root_commit != store.root_commit
        or [s for s in legacy.allowed_deviations if s.startswith(PREFIX)] != pins
        or repo.ref != "refs/heads/" + store.branch
        or default == repo.ref
        or (code_ref is not None and code_ref != default)
        or policy.digest != declaration
        or _committed_file(repo, current, config.workflow.file).digest != workflow
    ):
        raise ValueError("historical approval scope mismatch")
    expected = rfc8785.dumps(
        dict(
            schema="aitm.history-approval/v1",
            store_uuid=store.uuid,
            code_repository=store.code_repository,
            planning_repository=store.repository,
            code_ref=default,
            planning_ref=repo.ref,
            root=store.root_commit,
            tip=tip,
            adapter=legacy.adapter_version,
            declaration=declaration,
            workflow=workflow,
            pin=pins[0],
        )
    )
    for tree in before, current:
        if _committed_file(repo, tree, APPROVAL).content != expected:
            raise ValueError("history approval must be unchanged and exact")
    return pins[0]
