"""Source review must bind complete retained evidence to an independent session."""

import json
from dataclasses import replace
from hashlib import sha256

import pytest

from aitm_core.models.config import SourcePolicy
from aitm_core.models.source_review import (
    CodeReviewSource,
    DeliverableReviewSource,
    ReviewBindingHistory,
    ReviewObservation,
    ReviewRecovery,
)
from aitm_core.reviews.source_record import SourceReviewRefusal, validate_source_review
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant


def digest(data):
    return sha256(data).hexdigest()


@pytest.fixture
def review():
    author = Participant("desktop", "first", "codex")
    recovery_author = Participant("cli", "second", "claude")
    reviewer = Participant("cli", "reviewer", "grok")
    identities = IdentityMapping(
        "retained-session-observations",
        (
            IdentityBinding(author, "implementer-1", "openai"),
            IdentityBinding(recovery_author, "implementer-2", "anthropic"),
            IdentityBinding(reviewer, "reviewer-1", "xai"),
            IdentityBinding(
                Participant("cli", "first-alias", "codex"),
                "implementer-1",
                "openai",
            ),
            IdentityBinding(
                Participant("cli", "same-provider", "codex"),
                "reviewer-2",
                "openai",
            ),
        ),
    )
    manifest = b'{"locked-inputs":[]}'
    source = CodeReviewSource(
        kind="code",
        repository="owner/project",
        scope="refs/heads/trunk",
        base="1" * 40,
        head="2" * 40,
        tree="3" * 40,
        input_manifest=digest(manifest),
    )
    history = ReviewBindingHistory(
        story=77,
        attempt="attempt-1",
        generation=3,
        source=source,
        implementations=(author, recovery_author),
        identities=identities,
        source_bytes=manifest,
    )
    policy = SourcePolicy(
        record_schema="aitm.source-review/v1",
        independence="distinct-session",
        assurances=("declared-manual",),
    )
    responses = {"review/response.md": b"The exact change passes."}
    payload = {
        "schema": "aitm.source-review/v1",
        "record_id": "source-review-1",
        "story": 77,
        "attempt": "attempt-1",
        "generation": 3,
        "source": source.model_dump(mode="json"),
        "implementations": [
            {
                "namespace": item.namespace,
                "session": item.session,
                "provider": item.provider,
            }
            for item in (author, recovery_author)
        ],
        "reviewer": {
            "participant": {
                "namespace": reviewer.namespace,
                "session": reviewer.session,
                "provider": reviewer.provider,
            },
            "host": "review-host",
            "model": "reviewer-model",
            "effort": "high",
            "provenance": "retained-session-observations",
        },
        "reviewed_at": None,
        "verdict": "pass",
        "findings": [
            {"finding_id": "F1", "required": True, "disposition": "resolved"},
            {"finding_id": "F2", "required": False, "disposition": "open"},
        ],
        "responses": [
            {"path": path, "digest": digest(raw)} for path, raw in responses.items()
        ],
        "adapter_version": "1",
        "assurance": "declared-manual",
    }
    return payload, responses, history, policy


def validate(review):
    payload, responses, history, policy = review
    return validate_source_review(
        json.dumps(payload).encode(), responses, history, policy
    )


def test_source_review_record(review):
    payload, responses, _, _ = review
    raw = json.dumps(payload).encode()
    result = validate(review)
    assert result.record.record_id == "source-review-1"
    assert result.record.generation == 3
    assert result.record.verdict == "pass"
    assert result.record_digest == digest(raw)
    assert result.record_bytes == raw
    assert dict(result.retained_files) == responses
    responses.clear()
    assert dict(result.retained_files) == {
        "review/response.md": b"The exact change passes."
    }


def test_review_accepts_exact_spike_deliverable(review):
    payload, responses, history, policy = review
    deliverable = b"research notes"
    source = DeliverableReviewSource(
        kind="deliverable",
        scope="research",
        path="research.md",
        digest=digest(deliverable),
        baseline="published-research-inputs",
    )
    payload["source"] = source.model_dump(mode="json")
    result = validate(
        (
            payload,
            responses,
            replace(history, source=source, source_bytes=deliverable),
            policy,
        )
    )
    assert result.record.source == source


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schema", "aitm.source-review/v2"),
        ("story", 78),
        ("attempt", "stale-attempt"),
        ("generation", 2),
        ("verdict", "maybe"),
    ],
)
def test_refuses_unknown_schema_or_wrong_review_coordinates(review, field, value):
    review[0][field] = value
    with pytest.raises(SourceReviewRefusal):
        validate(review)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("repository", "another/project"),
        ("scope", "refs/heads/other"),
        ("base", "4" * 40),
        ("head", "4" * 40),
        ("tree", "4" * 40),
        ("input_manifest", "4" * 64),
    ],
)
def test_every_source_coordinate_must_match_retained_inputs(review, field, value):
    review[0]["source"][field] = value
    with pytest.raises(SourceReviewRefusal):
        validate(review)


@pytest.mark.parametrize(
    "path",
    ["../response.md", "/response.md", "review//response.md", "review\\response.md"],
)
def test_refuses_noncanonical_response_path_even_with_matching_bytes(review, path):
    payload, responses, _, _ = review
    payload["responses"][0]["path"] = path
    responses[path] = responses.pop("review/response.md")
    with pytest.raises(SourceReviewRefusal):
        validate(review)


@pytest.mark.parametrize("content", [None, b"changed response", b""])
def test_response_claims_require_exact_retained_bytes(review, content):
    _, responses, _, _ = review
    if content is None:
        responses.clear()
    else:
        responses["review/response.md"] = content
    with pytest.raises(SourceReviewRefusal):
        validate(review)


def test_review_record_id_cannot_be_rebound_to_changed_bytes(review):
    payload, responses, history, policy = review
    prior = validate(review)
    history = replace(
        history, retained_record_digests={"source-review-1": prior.record_digest}
    )
    assert (
        validate((payload, responses, history, policy)).record_digest
        == prior.record_digest
    )
    payload["reviewer"]["effort"] = "medium"
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, history, policy))


@pytest.mark.parametrize(
    "participant",
    [
        {"namespace": "cli", "session": "first-alias", "provider": "codex"},
        {"namespace": "cli", "session": "second", "provider": "claude"},
        {"namespace": "cli", "session": "unknown", "provider": "grok"},
        {"namespace": "cli", "session": "reviewer", "provider": "codex"},
    ],
)
def test_independence_refuses_aliases_unknown_and_conflicting_identities(
    review, participant
):
    review[0]["reviewer"]["participant"] = participant
    with pytest.raises(SourceReviewRefusal):
        validate(review)


def test_every_retained_implementing_session_must_be_disclosed(review):
    review[0]["implementations"].pop()
    with pytest.raises(SourceReviewRefusal):
        validate(review)


def test_distinct_providers_are_required_when_configured(review):
    payload, responses, history, policy = review
    payload["reviewer"]["participant"] = {
        "namespace": "cli",
        "session": "same-provider",
        "provider": "codex",
    }
    validate(review)
    strict_policy = policy.model_copy(update={"independence": "distinct-provider"})
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, history, strict_policy))


def test_declared_review_cannot_satisfy_observed_only_policy(review):
    payload, responses, history, policy = review
    strict_policy = policy.model_copy(update={"assurances": ("runtime-observed",)})
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, history, strict_policy))


def test_provider_assurance_requires_exact_observation_and_retained_proof(review):
    payload, responses, history, policy = review
    proof = b"authenticated provider observation"
    payload["assurance"] = "provider-signed"
    payload["proof"] = {"path": "review/observation.json", "digest": digest(proof)}
    responses["review/observation.json"] = proof
    policy = policy.model_copy(update={"assurances": ("provider-signed",)})
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, history, policy))
    observation = ReviewObservation(
        assurance="provider-signed",
        record_digest=digest(json.dumps(payload).encode()),
        proof_digest=digest(proof),
    )
    history = replace(history, observation=observation)
    result = validate((payload, responses, history, policy))
    assert result.record.assurance == "provider-signed"
    assert dict(result.retained_files)["review/observation.json"] == proof
    payload["verdict"] = "changes"
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, history, policy))


def test_a_pass_cannot_leave_a_required_finding_open(review):
    review[0]["findings"][0]["disposition"] = "open"
    with pytest.raises(SourceReviewRefusal):
        validate(review)
    review[0]["verdict"] = "changes"
    assert validate(review).record.verdict == "changes"


def test_recovery_preserves_exact_reviewed_generation_and_source(review):
    payload, responses, history, policy = review
    payload["generation"] = 2
    recovery = ReviewRecovery(
        reviewed_generation=2,
        current_generation=3,
        source=history.source,
    )
    recovered = replace(history, recovery=recovery)
    assert validate((payload, responses, recovered, policy)).record.generation == 2
    payload["generation"] = 1
    with pytest.raises(SourceReviewRefusal):
        validate((payload, responses, recovered, policy))


def test_refuses_changes_to_trusted_input_bytes(review):
    payload, responses, history, policy = review
    with pytest.raises(SourceReviewRefusal):
        validate(
            (payload, responses, replace(history, source_bytes=b"changed"), policy)
        )


def test_refuses_duplicate_json_keys_before_interpretation(review):
    payload, responses, history, policy = review
    raw = b'{"story":78,' + json.dumps(payload).encode()[1:]
    with pytest.raises(SourceReviewRefusal):
        validate_source_review(raw, responses, history, policy)
