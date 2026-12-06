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


@pytest.fixture
def active_delivery(git_delivery, monkeypatch):
    from types import SimpleNamespace

    from aitm_core.delivery import record
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.common import PublicationOutcome
    from aitm_core.models.evidence import ReviewActivated

    request, _ = git_delivery
    review = request.review
    source = review.reviewed
    revision = "workflow-revision"
    activation = ReviewActivated(
        attempt=review.attempt,
        generation=review.generation,
        review_id=review.review_id,
        source=SourceSnapshot(commit=source.head, tree=source.tree),
        policy_digest=review.policy_digest,
        activation_capture=review.activation_capture,
        proof_refs=review.proof_refs,
        reason="qualified review",
    )
    row = SimpleNamespace(
        payload=activation, envelope=SimpleNamespace(id=review.activation_event)
    )
    repo = SimpleNamespace(
        ref="refs/heads/planning",
        _run=lambda *_: SimpleNamespace(returncode=0, stdout=source.head.encode()),
    )
    view = SimpleNamespace(
        story=review.story,
        repo=repo,
        snapshot=object(),
        publication=PublicationOutcome.VERIFIED,
        authority=SimpleNamespace(
            workspace=SimpleNamespace(
                installation=SimpleNamespace(
                    code_repository=request.target.repository,
                )
            )
        ),
        binding=SimpleNamespace(branch="refs/heads/work"),
        attempt=SimpleNamespace(
            started=SimpleNamespace(attempt=review.attempt),
            generation=review.generation,
            clock_mode="review-stopped",
        ),
        life=SimpleNamespace(
            graduation=SimpleNamespace(delivery_target=request.target),
            workflow_state=SimpleNamespace(
                state_id=record.HOSTED_DELIVERY.review, revision=revision
            ),
        ),
        evidence=SimpleNamespace(
            effective_reviews={review.review_id: activation},
            reviews={
                review.review_id: SimpleNamespace(
                    generation=review.generation, capsule_digest=review.capsule_digest
                )
            },
            facts={"core.review.activated": (row,)},
        ),
        policy=SimpleNamespace(
            workflow=SimpleNamespace(digest=revision),
            source=SimpleNamespace(digest=review.policy_digest),
        ),
        capsules={review.review_id: (b"capsule", SimpleNamespace(record=b"envelope"))},
    )

    def parse(raw):
        assert raw == b"envelope"
        return SimpleNamespace(source=source)

    monkeypatch.setattr(
        record, "SourceReviewRecord", SimpleNamespace(model_validate_json=parse)
    )
    return view, request


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("non-current review", "current effective review and literal delivery target"),
        ("different target", "does not cover the literal target"),
        ("different generation", "no exact retained verdict generation"),
        ("missing branch", "reviewed work branch is unavailable"),
        ("moved ref", "reviewed work ref has moved"),
        ("missing activation", "exact activation envelope is unavailable"),
    ],
)
def test_review_for_delivery_requires_current_pins_and_exact_activation(
    active_delivery, case, reason
):
    from types import SimpleNamespace

    from aitm_core.delivery import record

    view, request = active_delivery
    assert record._effective(view, request.review.review_id) == request.review
    if case == "non-current review":
        view.attempt.clock_mode = "active"
    elif case == "different target":
        view.life.graduation.delivery_target = request.target.model_copy(
            update={
                "ref": "refs/heads/unreviewed",
            }
        )
    elif case == "different generation":
        view.evidence.reviews[request.review.review_id].generation += 1
    elif case == "missing branch":
        view.binding.branch = None
    elif case == "moved ref":
        view.repo._run = lambda *_: SimpleNamespace(returncode=0, stdout=b"4" * 40)
    else:
        view.evidence.facts = {}
    with pytest.raises(record.ReviewUnavailable, match=reason):
        record._effective(view, request.review.review_id)


@pytest.mark.parametrize("status", ["refused", "unavailable"])
def test_record_delivery_does_not_retain_unqualified_observation(
    active_delivery, status, monkeypatch
):
    from contextlib import nullcontext

    from aitm_core.delivery import record
    from aitm_core.services import ServicePorts

    view, request = active_delivery
    authority = view.authority
    authority.workspace.lock = nullcontext
    authority.workspace.installation.code_remote = "fixture-remote"
    authority.ports = ServicePorts(ordinary_delivery_observation=lambda *_: None)
    monkeypatch.setattr(record, "_load", lambda _: view)
    monkeypatch.setattr(record, "_retain", lambda *_: pytest.fail("no proof exists"))

    def observe(repo, requested, *, remote, observer):
        assert (repo, requested, remote, observer) == (
            view.repo,
            request,
            "fixture-remote",
            authority.ports.ordinary_delivery_observation,
        )
        return record.DeliveryResult(status, "observer rejected evidence")

    monkeypatch.setattr(record, "observe_delivery", observe)
    result = record.record_delivery(
        authority, request.review.review_id, request.merge_base, request.method
    )
    assert result.command.local == status
    assert result.command.evidence == ("observer rejected evidence",)
    assert result.snapshot is view.snapshot


def test_retention_refuses_receipt_bytes_without_matching_event(
    active_delivery, archive
):
    from aitm_core.delivery import record

    view, _ = active_delivery
    target, review, observation = archive
    proof = observe_archive(review, target, lambda *_: observation).proof
    assert proof is not None
    view.snapshot = type("PinnedSnapshot", (), {"tree": "evidence-tree"})()
    view.repo.read_blobs = lambda _, paths: dict.fromkeys(paths, proof.content)
    result = record._retain(
        view, proof, lambda: pytest.fail("unpaired receipt cannot be retained")
    )
    assert result.command.local == "conflict"
    assert result.reason == "Retained delivery receipt and event disagree."


def test_receipt_digest_alone_does_not_admit_an_invalid_typed_payload(archive):
    target, review, observation = archive
    proof = observe_archive(review, target, lambda *_: observation).proof
    assert proof is not None
    raw = b'{"unrecognized":true}\n'
    fact = _verified_fact(proof).model_copy(
        update={"receipt_digest": sha256(raw).hexdigest()}
    )
    assert read_delivery_proof(raw, fact) is None
