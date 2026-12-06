"""Versioned delivery evidence refuses unqualified archive and Git coordinates."""

from hashlib import sha256

import pytest

from aitm_core.delivery.observe import ArchiveObservation, observe_archive
from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.delivery.record import _verified_fact, read_delivery_proof
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import DeliverableReviewSource


@pytest.fixture
def archive():
    target = DeliveryTarget(repository="fixture", ref="refs/heads/trunk")
    data = b"retained research bytes"
    digest = sha256(data).hexdigest()
    review = DeliveryReview(
        story=16,
        attempt="attempt-1",
        generation=2,
        review_id="archive-review",
        activation_event="activated",
        capsule_digest="a" * 64,
        policy_digest="b" * 64,
        activation_capture=None,
        reviewed=DeliverableReviewSource(
            kind="deliverable",
            scope="archive",
            path="research/report.md",
            digest=digest,
            baseline="pinned-baseline",
        ),
        proof_refs=("planning:review",),
    )
    observation = ArchiveObservation(
        target=target,
        digest=digest,
        content=data,
        authority="fixture-archive",
        proof_refs=("archive:bytes",),
    )
    return target, review, observation


def test_archive_receipt_round_trips_exact_bytes_and_event(archive):
    target, review, observation = archive
    result = observe_archive(review, target, lambda *_: observation)
    assert (
        result.status == "verified"
        and result.proof.archive_digest == review.reviewed.digest
    )
    proof = result.proof
    event = _verified_fact(proof)
    assert read_delivery_proof(proof.content, event) == proof
    assert read_delivery_proof(proof.content + b"\n", event) is None
    assert (
        read_delivery_proof(proof.content, event.model_copy(update={"generation": 3}))
        is None
    )


@pytest.mark.parametrize("changed", ["digest", "target", "content"])
def test_archive_requires_the_exact_approved_acceptance(archive, changed):
    target, review, observation = archive
    values = {
        "digest": "f" * 64,
        "content": b"changed archived bytes",
        "target": target.model_copy(update={"ref": "refs/heads/other"}),
    }
    wrong = observation.model_copy(update={changed: values[changed]})
    assert observe_archive(review, target, lambda *_: wrong).status == "refused"


def test_archive_is_unavailable_without_registered_observation(archive):
    target, review, _ = archive
    assert observe_archive(review, target, None).status == "unavailable"


def test_archive_proof_refuses_git_authority(archive):
    target, review, observation = archive
    result = observe_archive(review, target, lambda *_: observation)
    wire = result.proof.model_dump(by_alias=True)
    with pytest.raises(ValueError, match="disagrees with reviewed deliverable"):
        type(result.proof).model_validate(wire | {"authority": "ordinary-git"})


@pytest.fixture
def git_delivery(archive):
    from aitm_core.delivery.observe import DeliveryInputs, DeliveryObservation
    from aitm_core.models.source_review import CodeReviewSource

    target, review, _ = archive
    base, head, tree = ("1" * 40, "2" * 40, "3" * 40)
    review = review.model_copy(
        update={
            "activation_capture": "c" * 64,
            "reviewed": CodeReviewSource(
                kind="code",
                repository=target.repository,
                scope=target.ref,
                base=base,
                head=head,
                tree=tree,
                input_manifest="d" * 64,
            ),
        }
    )
    return (
        DeliveryInputs(
            target=target,
            previous_target=base,
            merge_base=base,
            method="fast-forward",
            review=review,
        ),
        DeliveryObservation(
            target=target,
            previous=base,
            result=head,
            method="fast-forward",
            authority="fixture-remote",
            proof_refs=("remote:ordinary-update",),
        ),
    )


@pytest.mark.parametrize(
    ("symbolic_code", "show_code", "history", "reason", "status"),
    [
        (0, 0, (), "literal ref", "refused"),
        (1, 1, (), "ref is unavailable", "unavailable"),
        (1, 0, (), "no observed ordinary edge", "unavailable"),
        (
            1,
            0,
            (b"stale\0merge fixture: Fast-forward", b"prior\0commit"),
            "target and reflog moved",
            "refused",
        ),
    ],
)
def test_local_observation_requires_literal_ref_and_current_ref_history(
    git_delivery, symbolic_code, show_code, history, reason, status
):
    from subprocess import CompletedProcess
    from types import SimpleNamespace

    from aitm_core.delivery.observe import observe_delivery

    request, observed = git_delivery

    def run(*arguments):
        if arguments == ("symbolic-ref", "-q", request.target.ref):
            return CompletedProcess(arguments, symbolic_code)
        assert arguments == ("show-ref", "--verify", "--hash", request.target.ref)
        return CompletedProcess(arguments, show_code, stdout=observed.result.encode())

    def reflog(ref, *, limit):
        assert (ref, limit) == (request.target.ref, 2)
        return history

    repo = SimpleNamespace(_run=run, reflog_rows=reflog, _oid=lambda value: value)
    result = observe_delivery(repo, request)
    assert result.status == status and reason in result.reason
    assert result.proof is None


@pytest.mark.parametrize(
    ("condition", "status", "reason"),
    [
        ("no-op", "refused", "pinned literal inputs"),
        ("changed merge base", "refused", "pinned merge base changed"),
        ("different result", "refused", "must deliver the exact reviewed source"),
        ("read failure", "unavailable", "commit read failed"),
    ],
)
def test_observed_fast_forward_requires_exact_authorized_history_and_source(
    git_delivery, condition, status, reason, monkeypatch
):
    from aitm_core.delivery import observe
    from aitm_core.models.attempts import SourceSnapshot

    request, observed = git_delivery
    if condition == "no-op":
        observed = observed.model_copy(update={"result": observed.previous})
    elif condition == "different result":
        observed = observed.model_copy(update={"result": "4" * 40})
    repo = object()

    def commit(repository, sha):
        assert condition != "no-op", "contradictory evidence reached Git"
        assert repository is repo
        if condition == "read failure":
            raise OSError("commit read failed")
        return SourceSnapshot(commit=sha, tree=request.review.reviewed.tree), (
            observed.previous,
        )

    monkeypatch.setattr(observe, "commit_and_parents", commit)
    monkeypatch.setattr(
        observe,
        "exact_merge_base",
        lambda *_: (
            "5" * 40 if condition == "changed merge base" else request.merge_base
        ),
    )
    result = observe.observe_delivery(
        repo, request, remote=observed.authority, observer=lambda *_: observed
    )
    assert result.status == status and reason in result.reason
    assert result.proof is None


def test_git_delivery_inputs_refuse_an_archive_review(archive):
    from aitm_core.delivery.observe import DeliveryInputs

    target, review, _ = archive
    tip = "1" * 40
    with pytest.raises(ValueError, match="exact effective review"):
        DeliveryInputs(
            target=target,
            previous_target=tip,
            merge_base=tip,
            method="fast-forward",
            review=review,
        )


def test_archive_delivery_refuses_a_code_review(git_delivery):
    request, _ = git_delivery
    result = observe_archive(request.review, request.target, None)
    assert result.status == "refused" and "reviewed deliverable" in result.reason
