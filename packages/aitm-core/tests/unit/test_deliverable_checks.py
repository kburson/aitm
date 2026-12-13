"""Contract tests for the shared authored Spike check declaration."""

from hashlib import sha256
from json import dumps

import pytest

from aitm_core.documents import canonicalize
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.lifecycle import DocumentAcceptance

STORY = 16
PLAN = ".aitm/stories/000/16/plan/accepted.md"
POLICY = "d" * 64
COMMAND = "uv run python check_spike.py research.txt"
CHECK = {"check_id": "verify-report", "command": COMMAND}


def authored_plan(*, checks=None):
    header = {"schema": "aitm.doc/v1", "story": STORY, "role": "plan"}
    if checks is not None:
        header["deliverable-checks"] = {
            "schema": "aitm.deliverable-checks/v1",
            "checks": checks,
        }
    return b"---\n" + dumps(header).encode() + b"\n---\n# Accepted test plan\n"


def acceptance(raw):
    identity = canonicalize(raw, DocumentSchema())
    return DocumentAcceptance(
        role="plan",
        path=PLAN,
        canonical_version="aitm.authored-content/v1",
        canonical_digest=identity.canonical_sha256,
        raw_digest=identity.raw_sha256,
        review_refs=("fixture-accepted",),
        levels=("sar",),
        policy_digest=POLICY,
        source_planning_sha="a" * 40,
        plan_generation=1,
    )


def pinned(raw, accepted=None):
    from aitm_core.verification.checks import pin_deliverable_checks

    accepted = acceptance(raw) if accepted is None else accepted
    return pin_deliverable_checks(
        STORY,
        accepted,
        raw,
        expected_plan_digest=accepted.canonical_digest,
        policy_digest=POLICY,
    )


def test_declared_check_is_pinned_to_the_authored_plan():
    raw = authored_plan(checks=[CHECK])
    (check,), read = pinned(raw)
    assert (check.check_id, check.command) == ("verify-report", COMMAND)
    assert (read.path, read.digest) == (PLAN, sha256(raw).hexdigest())


def test_substituting_a_command_invalidates_an_accepted_plan():
    raw = authored_plan(checks=[CHECK])
    accepted = acceptance(raw)
    edited = authored_plan(checks=[{**CHECK, "command": COMMAND + " different-file"}])
    assert acceptance(edited).canonical_digest != accepted.canonical_digest
    with pytest.raises(ValueError):
        pinned(edited, accepted)


def test_explicit_empty_check_list_is_valid_for_format_only():
    checks, _read = pinned(authored_plan(checks=[]))
    assert checks == ()


@pytest.mark.parametrize(
    "checks",
    [
        None,
        [CHECK, CHECK],
        [{**CHECK, "command": "python check_spike.py"}],
        [{**CHECK, "check_id": ""}],
    ],
    ids=["omitted", "duplicate", "unmanaged", "empty-id"],
)
def test_no_executable_authority_from_invalid_declaration(checks):
    with pytest.raises(ValueError):
        pinned(authored_plan(checks=checks))
