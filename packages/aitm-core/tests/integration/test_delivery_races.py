"""Qualify local managed delivery on disposable Git refs with installed review authority."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from json import loads
from pathlib import Path
from tempfile import mkdtemp
from unittest.mock import patch

import pytest

from aitm_core.delivery import mutate
from aitm_core.delivery.intent import DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.reconcile import read_claim, reconcile_delivery
from aitm_core.delivery.record import (
    _effective,
    delivery_proof_path,
    read_delivery_proof,
)
from aitm_core.reviews.activation import ReviewAuthority, _load
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts
from aitm_core.setup.init import _active_installation
from aitm_core.store.gate import COOPERATIVE_LIMIT, RefIdentity, _receipt_path
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c61 import PLANNING, TARGET, cli, git
from tests.integration.test_core_walk import (
    FixturePolicy,
    LocalWalk,
    _isolated_git,
    _verified_review,
)
from tests.support.shared_store import SharedStoreFixture, run_schedule


@dataclass(frozen=True)
class Observation:
    case: str
    status: str
    reason: str | None
    claim: str
    target: str
    planning: str
    proof: str | None
    publication: str | None


@dataclass(frozen=True)
class QualificationReport:
    observations: tuple[Observation, ...]


@dataclass(frozen=True)
class Candidate:
    walk: LocalWalk
    authority: ReviewAuthority
    intent: DeliveryIntent
    grant: TargetMutationGrant

    def restarted(self):
        installation, _ = _active_installation(Repository(self.walk.root, PLANNING))
        return replace(self.authority, workspace=Workspace(installation))

    def log(self):
        return git(self.walk.root, "reflog", "show", "--format=%H %gs", TARGET)

    def target(self):
        return git(self.walk.root, "rev-parse", TARGET)


def _candidate(fixture: SharedStoreFixture, name: str) -> Candidate:
    # C64 provides a disposable directory and barriers. All Git authority is C49's.
    scratch = Path(mkdtemp(prefix=name + "-", dir=fixture.remote.parent))
    policy = scratch / "review.toml"
    policy.write_text(
        '[review]\nschema = "aitm.review-policy/v1"\nid = "c66-disposable"\n'
        '[review.documents]\nbinding = "exact-content"\ndesign_coverage = "own-document"\n'
        'design = ["xpr"]\nplan = ["sar"]\nassurances = ["declared-manual"]\n'
        '[review.source]\nrecord_schema = "aitm.source-review/v1"\n'
        'independence = "distinct-session"\nassurances = ["declared-manual"]\n'
        "[review.exceptions]\nenabled = false\n"
    )
    walk = LocalWalk(FixturePolicy("default", policy), scratch)
    author = walk.pickup()
    source = walk.work(author)
    receipt, activation = _verified_review(walk, author, source)
    authority = ReviewAuthority(
        Workspace(walk.installation),
        walk.story,
        author.identity,
        author.generation,
        author.session,
    )
    view = _load(authority)
    review = _effective(view, activation["data"]["review_id"])
    assert (
        receipt.capture_manifest
        == review.activation_capture
        == review.reviewed.input_manifest
    )
    assert (
        review.activation_event == activation["id"]
        and receipt.proof in review.proof_refs
    )
    assert (
        walk.installation.code_remote is None
        and walk.installation.store.planning_remote is None
    )
    intent = DeliveryIntent(
        review=review,
        target=view.life.delivery_target,
        previous_target=walk.baseline.commit,
        merge_base=walk.baseline.commit,
        method="fast-forward",
        result=source,
    )
    assert intent.target.ref == TARGET
    grant = TargetMutationGrant(
        intent=intent.digest,
        authorization="disposable-local-target",
        proof_refs=(f"c66:{TARGET}:{intent.digest}",),
    )
    ports = ServicePorts(
        delivery_mutation_authority=lambda request: grant if request == intent else None
    )
    assert ports.story_exit_guards is None
    return Candidate(walk, replace(authority, ports=ports), intent, grant)


def _observe(candidate, case, outcome, *, retained):
    walk, intent = candidate.walk, candidate.intent
    view = _load(candidate.restarted())
    claim = read_claim(view, intent)
    assert claim is not None and claim.grant == candidate.grant
    assert (
        claim.binding == view.binding.identity
        and claim.code_revision == intent.previous_target
    )
    assert not current_attempt(view.state).closed
    terminal_events = {
        "core.signoff.recorded",
        "core.outcome.recorded",
        "core.attempt.closed",
    }
    assert not any(
        loads(row)["type"] in terminal_events for row in view.raw.splitlines()
    )
    assert len(view.evidence.facts["core.delivery.admitted"]) == 1
    rows = view.evidence.facts.get("core.delivery.verified", ())
    assert len(rows) == int(retained)
    proof = outcome.proof
    marker = f"{intent.result.commit} aitm-managed-delivery:{intent.digest}"
    assert candidate.log().splitlines().count(marker) == int(proof is not None)
    assert candidate.target() == (
        intent.result.commit if proof is not None else intent.previous_target
    )
    if proof is not None:
        assert proof.review == intent.review and proof.target == intent.target
        assert (proof.authority, proof.method, proof.result) == (
            "managed-git",
            "fast-forward",
            intent.result,
        )
        assert proof.previous_target == proof.merge_base == intent.previous_target
        assert proof.ordered_parents == (intent.previous_target,)
        assert git(walk.root, "rev-parse", TARGET + "^{tree}") == intent.result.tree
        assert proof.proof_refs == (
            f"delivery-claim:{claim.digest}",
            f"git-ref-effect:{intent.operation}:{intent.previous_target}:{intent.result.commit}",
            *claim.grant.proof_refs,
        )
        raw = walk.blob(view.snapshot, delivery_proof_path(walk.story, proof.digest))
        if retained:
            (event,) = rows
            assert event.payload.receipt_digest == proof.digest
            assert (
                raw == proof.content
                and read_delivery_proof(raw, event.payload) == proof
            )
        else:
            assert raw is None
    publication = None
    if retained:
        assert proof is not None
        assert outcome.planning.command.local == "completed"
        publication = outcome.planning.command.publication
        assert publication == "not-applicable"
    return Observation(
        case,
        outcome.status,
        outcome.reason,
        claim.digest,
        candidate.target(),
        view.snapshot.revision,
        proof.digest if proof else None,
        publication,
    )


def _refused(candidate, authority, expected):
    before = candidate.walk.published()[:2], candidate.log()
    outcome = mutate.execute_delivery(authority, candidate.intent)
    assert (outcome.status, outcome.reason) == expected
    assert (candidate.walk.published()[:2], candidate.log()) == before
    assert read_claim(_load(candidate.authority), candidate.intent) is None


def _admission(fixture):
    candidate = _candidate(fixture, "admission")
    walk, authority, intent = candidate.walk, candidate.authority, candidate.intent
    conflict = ("conflict", "The literal target moved or is checked out.")
    racer = walk.scratch / "occupied"
    git(walk.root, "worktree", "add", "-q", str(racer), "trunk")
    _refused(candidate, authority, conflict)
    git(walk.root, "worktree", "remove", str(racer))
    git(walk.root, "update-ref", TARGET, intent.result.commit, intent.previous_target)
    _refused(candidate, authority, conflict)
    git(walk.root, "update-ref", TARGET, intent.previous_target, intent.result.commit)
    _refused(
        candidate,
        replace(authority, generation=authority.generation + 1),
        ("refused", "The binding receipt is stale or belongs to another holder."),
    )
    _refused(
        candidate,
        replace(authority, ports=ServicePorts()),
        ("pending", "Explicit target mutation authority is unavailable."),
    )
    outcome = mutate.execute_delivery(authority, intent)
    assert outcome.status == "verified", outcome
    observed = _observe(candidate, "admission", outcome, retained=True)
    before = walk.published()[:2]
    signoff, code = cli(walk.root, *walk.signoff("managed", authority.require()))
    assert (code, signoff["local"], signoff["evidence"]) == (
        1,
        "refused",
        ["verified-delivery-required"],
    )
    assert (
        walk.published()[:2] == before
        and not current_attempt(walk.published()[2]).closed
    )
    return observed


@pytest.fixture
def shared(tmp_path, monkeypatch):
    _isolated_git(monkeypatch)
    with SharedStoreFixture.create(
        tmp_path, tmp_path / "schedule-failure.json"
    ) as fixture:
        yield fixture


def test_local_delivery_admission(shared):
    assert _admission(shared).publication == "not-applicable"


def _restart(candidate, status, reason):
    log = candidate.log()
    # Both explicit reconciliation and retry of the original command must only observe.
    with patch.object(mutate, "_cas_target", wraps=mutate._cas_target) as dispatch:
        outcome = reconcile_delivery(candidate.restarted(), candidate.intent)
        assert (outcome.status, outcome.reason) == (status, reason), outcome
        before = candidate.walk.published()[:2]
        retried = mutate.execute_delivery(candidate.restarted(), candidate.intent)
        dispatch.assert_not_called()
    assert (retried.status, retried.reason, retried.proof) == (
        status,
        reason,
        outcome.proof,
    )
    assert candidate.walk.published()[:2] == before and candidate.log() == log
    return outcome


def _crash(fixture, after):
    name = "after-cas" if after else "before-cas"
    candidate = _candidate(fixture, name)
    intent = candidate.intent
    real_cas = mutate._cas_target

    def interrupt(repo, requested):
        assert requested == intent and repo.root == candidate.walk.root
        assert read_claim(_load(candidate.authority), intent) is not None
        if after:
            real_cas(repo, requested)
        raise OSError(name)

    with patch.object(mutate, "_cas_target", side_effect=interrupt) as dispatch:
        interrupted = mutate.execute_delivery(candidate.authority, intent)
        dispatch.assert_called_once()
    assert (interrupted.status, interrupted.reason) == ("pending", name)
    admitted = candidate.walk.published()[:2]
    view = _load(candidate.restarted())
    assert not view.evidence.facts.get("core.delivery.verified", ())
    assert candidate.target() == (
        intent.result.commit if after else intent.previous_target
    )
    reason = (
        None if after else "No positive target history proves the single-use effect."
    )
    outcome = _restart(candidate, "verified" if after else "pending", reason)
    if not after:
        assert candidate.walk.published()[:2] == admitted
    return _observe(candidate, name, outcome, retained=after)


def _checkout(fixture):
    candidate = _candidate(fixture, "checkout")
    walk, intent = candidate.walk, candidate.intent
    racer = walk.scratch / "external-worktree"
    git(
        walk.root, "worktree", "add", "-q", "--detach", str(racer), intent.result.commit
    )
    staged = racer / "staged.txt"
    staged.write_bytes(b"independent index entry\n")
    git(racer, "add", staged.name)
    staged.write_bytes(b"unsynchronized external work\n")
    index = Path(git(racer, "rev-parse", "--absolute-git-dir")) / "index"
    staged_entries = git(racer, "ls-files", "--stage")
    barrier = fixture.barrier(f"after-managed-cas-{intent.digest}")
    real_cas = mutate._cas_target
    inventory = []

    def concurrent_checkout():
        barrier.wait_until_paused()
        try:
            git(racer, "switch", "-q", "trunk")
            assert git(racer, "symbolic-ref", "HEAD") == TARGET
            assert git(racer, "ls-files", "--stage") == staged_entries
            inventory.append((index.read_bytes(), staged.read_bytes()))
        finally:
            barrier.release()

    with ThreadPoolExecutor(max_workers=1) as workers:

        def checkout_after_cas(repo, requested):
            real_cas(repo, requested)
            task = workers.submit(concurrent_checkout)
            barrier.pause()
            task.result()

        with patch.object(
            mutate, "_cas_target", side_effect=checkout_after_cas
        ) as dispatch:
            raced = mutate.execute_delivery(candidate.authority, intent)
            dispatch.assert_called_once()

    assert (raced.status, raced.reason) == (
        "conflict",
        f"An external checkout of {TARGET} was observed. Publication requires explicit checkout reconciliation. {COOPERATIVE_LIMIT}",
    )
    common = walk.repo.common_directory(strip_whitespace=True)
    path = _receipt_path(common / "aitm", RefIdentity(TARGET))
    fence_bytes = path.read_bytes()
    fence = loads(fence_bytes)
    assert (fence["schema"], fence["ref"], fence["worktrees"]) == (
        "aitm.checkout-fence/v1",
        TARGET,
        [str(racer.resolve())],
    )
    assert (fence["old"], fence["observed"], fence["candidate"]) == (
        intent.previous_target,
        intent.result.commit,
        intent.result.commit,
    )
    old, observed = fence["recovery_refs"]
    assert old.endswith("/old") and observed == old.removesuffix("/old") + "/observed"
    assert old.startswith("refs/aitm/recovery/checkout-")
    assert git(walk.root, "rev-parse", old, observed).splitlines() == [
        intent.previous_target,
        intent.result.commit,
    ]
    before = walk.published()[:2]
    outcome = _restart(
        candidate,
        "historical",
        "An external checkout fenced result publication pending explicit reconciliation.",
    )
    assert walk.published()[:2] == before and path.read_bytes() == fence_bytes
    assert inventory == [(index.read_bytes(), staged.read_bytes())]
    assert staged.read_bytes() == b"unsynchronized external work\n"
    return _observe(candidate, "checkout", outcome, retained=False)


def _crashes(fixture):
    rows = {}

    def run_case(after):
        row = _crash(fixture, after)
        rows[after] = row
        return row.claim

    run_schedule(
        66, (("before", lambda: run_case(False)), ("after", lambda: run_case(True)))
    )
    return rows[False], rows[True]


def run_delivery_races(fixture: SharedStoreFixture) -> QualificationReport:
    """Observe all four independent outcomes through the same real Git cases as pytest."""
    with pytest.MonkeyPatch.context() as environment:
        _isolated_git(environment)
        return QualificationReport(
            (_admission(fixture), *_crashes(fixture), _checkout(fixture))
        )


def test_delivery_crash_reconcile(shared):
    before, after = _crashes(shared)
    assert (before.status, after.status) == ("pending", "verified")


def test_delivery_checkout_race(shared):
    assert _checkout(shared).status == "historical"
