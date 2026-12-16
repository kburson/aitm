"""Canonical v2 envelope. The caller must obtain the pin independently."""

from hashlib import sha256

import rfc8785

from .contract import (
    VERSION,
    Checkpoint,
    Contribution,
    Decision,
    Digest,
    Fact,
    PlanRevision,
    Quantity,
    Record,
    Ref,
    Report,
    Scope,
    Story,
)


class TrustedPin(Record):
    project: Ref
    root: Story
    story: Story
    tree: Digest
    version: str
    digest: Digest


class Rejected(ValueError):
    """Invalid or untrusted v2 envelope."""


class _Envelope(Record):
    report: Report
    digest: Digest


def _body(report: Report) -> dict:
    return report.model_dump(mode="json", exclude_defaults=True)


def encode(report: Report) -> bytes:
    body = _body(Report.model_validate(report))
    return rfc8785.dumps(
        {"report": body, "digest": sha256(rfc8785.dumps(body)).hexdigest()}
    )


def decode(raw: bytes, trusted_pin: TrustedPin) -> Report:
    try:
        envelope = _Envelope.model_validate_json(raw)
        pin = TrustedPin.model_validate(trusted_pin)
    except ValueError:
        raise Rejected("invalid metrics envelope or authority") from None
    report = envelope.report
    scope = report.scope
    if (pin.project, pin.root, pin.story, pin.tree, pin.version, pin.digest) != (
        scope.project,
        scope.root,
        scope.story,
        scope.tree,
        report.version,
        envelope.digest,
    ) or encode(report) != raw:
        raise Rejected("untrusted or noncanonical metrics envelope")
    return report


type Exchange = (
    Fact | Checkpoint | PlanRevision | Contribution | Quantity | Scope | Decision
)


def encode_record(record: Exchange) -> bytes:
    checked = type(record).model_validate(record)
    return rfc8785.dumps(
        {
            "version": VERSION,
            "kind": type(record).__name__,
            "record": checked.model_dump(mode="json", exclude_defaults=True),
        }
    )


def decode_record[T: Exchange](raw: bytes, expected: type[T]) -> T:
    """Decode a canonical adapter record. Authority checks remain mandatory."""
    import json

    try:
        record = expected.model_validate_json(rfc8785.dumps(json.loads(raw)["record"]))
    except (ValueError, TypeError, KeyError, RecursionError):
        raise Rejected("invalid exchange record") from None
    if encode_record(record) != raw:
        raise Rejected("unexpected or noncanonical exchange record")
    return record
