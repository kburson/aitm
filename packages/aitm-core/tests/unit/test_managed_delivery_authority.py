"""Fence managed delivery against stale or incomplete claims and ref history."""

from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from aitm_core.delivery import mutate, reconcile
from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.proofs import RevisionMapping, VerifiedDeliveryProof
from aitm_core.delivery.transforms import ApprovalObservation, ApprovedTransformation
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.reviews.topology import Participant
from tests.unit.test_c39 import archive as archive
from tests.unit.test_c39 import git_delivery as git_delivery
from tests.unit.test_c40 import plan as plan


@pytest.fixture
def delivery_claim(git_delivery):
    inputs, observed = git_delivery
    result = SourceSnapshot(commit=observed.result, tree=inputs.review.reviewed.tree)
    intent = DeliveryIntent(
        review=inputs.review,
        target=inputs.target,
        previous_target=inputs.previous_target,
        merge_base=inputs.merge_base,
        method=inputs.method,
        result=result,
    )
    return _claim(intent)


def _claim(intent):
    return DeliveryClaim(
        intent=intent,
        binding="implementer",
        code_revision="f" * 40,
        grant=TargetMutationGrant(
            intent=intent.digest,
            authorization="explicit-authority",
            proof_refs=("operator-grant",),
        ),
    )


@pytest.fixture
def transformed_claim(plan):
    approval = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=Participant("fixture", "independent", "provider"),
        proof_refs=("independent-review",),
    )
    approved = ApprovedTransformation(plan=plan, approval=approval)
    current = plan.inputs
    intent = DeliveryIntent(
        review=current.review,
        target=current.target,
        previous_target=current.previous_target,
        merge_base=current.merge_base,
        method=current.method,
        result=plan.result,
        transformation=approved,
    )
    return _claim(intent)


@pytest.mark.parametrize(
    "case", ["claim admitted", "missing durable bytes", "different admission operation"]
)
def test_managed_claim_requires_the_exact_admitted_fact_and_canonical_manifest(
    delivery_claim, case
):
    claim = delivery_claim
    intent = claim.intent
    row = SimpleNamespace(
        payload=reconcile.claim_fact(claim),
        envelope=SimpleNamespace(
            operation_id="other claim"
            if case == "different admission operation"
            else intent.operation,
            policy_digest=intent.review.policy_digest,
        ),
    )
    raw = None if case == "missing durable bytes" else claim.content
    repo = SimpleNamespace(read_blobs=lambda tree, paths: dict.fromkeys(paths, raw))
    view = SimpleNamespace(
        repo=repo,
        snapshot=SimpleNamespace(tree="planning-tree"),
        evidence=SimpleNamespace(facts={"core.delivery.admitted": (row,)}),
    )
    if case == "claim admitted":
        assert reconcile.read_claim(view, intent) == claim
    else:
        with pytest.raises(
            ValueError, match="missing or inconsistent|manifest disagree"
        ):
            reconcile.read_claim(view, intent)


@pytest.mark.parametrize("is_direct", [False, True])
def test_managed_target_read_requires_direct_literal_ref(delivery_claim, is_direct):
    ref = delivery_claim.intent.target.ref
    tip = delivery_claim.intent.result.commit
    observed = []

    def run(command, *args):
        observed.append((command, *args))
        if command == "symbolic-ref":
            return SimpleNamespace(returncode=int(is_direct))
        return SimpleNamespace(returncode=0, stdout=tip.encode())

    repo = SimpleNamespace(
        validate_ref_name=lambda _: None, _run=run, _oid=lambda value: value
    )
    if is_direct:
        assert reconcile.target_tip(repo, ref) == tip
        assert observed == [
            ("symbolic-ref", "-q", ref),
            ("show-ref", "--verify", "--hash", ref),
        ]
    else:
        with pytest.raises(ValueError, match="requires a direct literal target"):
            reconcile.target_tip(repo, ref)
        assert observed == [("symbolic-ref", "-q", ref)]


@pytest.mark.parametrize(
    "case",
    [
        "unavailable tip",
        "ref moved",
        "duplicate effect",
        "missing previous",
        "different previous",
        "history reordered",
        "non-ordinary move",
        "candidate changed",
    ],
)
def test_observed_proof_requires_one_positive_target_edge(
    delivery_claim, case, monkeypatch
):
    claim = delivery_claim
    intent = claim.intent
    result = intent.result.commit.encode()
    previous = intent.previous_target.encode()
    new_tip = b"9" * 40
    marker = f"aitm-managed-delivery:{intent.digest}".encode()
    rows = [result + b"\0" + marker, previous + b"\0commit: previous"]
    history = (result, previous)
    tip = result
    if case == "unavailable tip":
        tip = None
    elif case == "ref moved":
        tip = new_tip
    elif case == "duplicate effect":
        rows.append(previous + b"\0" + marker)
    elif case == "missing previous":
        rows.pop()
    elif case == "different previous":
        rows[1] = new_tip + b"\0commit: changed"
    elif case in {"history reordered", "non-ordinary move"}:
        tip = new_tip
        rows.insert(
            0,
            new_tip
            + (
                b"\0commit: later" if case == "history reordered" else b"\0reset: moved"
            ),
        )
        history = (
            (result, new_tip, previous)
            if case == "history reordered"
            else (new_tip, result, previous)
        )
    monkeypatch.setattr(
        reconcile, "target_tip", lambda *_: tip.decode() if tip else None
    )
    repo = SimpleNamespace(
        reflog_rows=lambda _: rows, first_parent_history=lambda _: history
    )

    def verify(repository, request, observed):
        assert case == "candidate changed" and repository is repo
        assert (
            observed.result == intent.result.commit and request.review == intent.review
        )
        return SimpleNamespace(proof=None)

    monkeypatch.setattr(reconcile, "verify_integration", verify)
    assert reconcile.observed_proof(repo, claim) is None


@pytest.mark.parametrize(
    "case", ["changed construction", "changed tree", "retained exact transform"]
)
def test_transformed_delivery_history_requires_approved_objects(
    transformed_claim, case, monkeypatch
):
    claim = transformed_claim
    intent = claim.intent
    approved = intent.transformation
    result = intent.result.commit.encode()
    previous = intent.previous_target.encode()
    rows = [
        result + f"\0aitm-managed-delivery:{intent.digest}".encode(),
        previous + b"\0commit: prior",
    ]
    monkeypatch.setattr(reconcile, "target_tip", lambda *_: result.decode())
    repo = SimpleNamespace(
        reflog_rows=lambda _: rows,
        first_parent_history=lambda _: (result, previous),
        read_commit_object=lambda _: (
            b"changed"
            if case == "changed construction"
            else approved.plan.construction[0].raw
        ),
    )
    changed = intent.result.model_copy(update={"tree": "e" * 40})
    monkeypatch.setattr(
        reconcile,
        "commit_and_parents",
        lambda *_: (
            changed if case == "changed tree" else intent.result,
            (intent.previous_target,),
        ),
    )
    proof = reconcile.observed_proof(repo, claim)
    if case == "retained exact transform":
        assert proof.result == intent.result and proof.mapping == approved.plan.mapping
        assert f"approved-transformation:{approved.digest}" in proof.proof_refs
    else:
        assert proof is None


@pytest.mark.parametrize(
    ("case", "status", "reason"),
    [
        ("different story", "refused", "belongs to another story"),
        ("claim missing", "pending", "durable delivery claim is unavailable"),
        ("read error", "pending", "reflog unavailable"),
        ("effect missing", "pending", "No positive target history"),
        ("review unavailable", "historical", "superseded delivery authority"),
        ("holder replaced", "historical", "superseded delivery authority"),
        ("publication pending", "pending", "result publication is pending"),
    ],
)
def test_reconcile_preserves_historical_evidence_and_waits_for_verified_publication(
    delivery_claim, case, status, reason, monkeypatch
):
    claim = delivery_claim
    intent = claim.intent
    authority = SimpleNamespace(
        story=intent.review.story + int(case == "different story"),
        workspace=SimpleNamespace(lock=nullcontext),
    )
    view = SimpleNamespace(
        repo=object(),
        publication=PublicationOutcome.VERIFIED,
        attempt=SimpleNamespace(closed=False),
        binding=SimpleNamespace(
            identity="other" if case == "holder replaced" else claim.binding
        ),
    )
    proof = VerifiedDeliveryProof(
        review=intent.review,
        target=intent.target,
        authority="ordinary-git",
        method=intent.method,
        previous_target=intent.previous_target,
        merge_base=intent.merge_base,
        result=intent.result,
        ordered_parents=(intent.previous_target,),
        mapping=(RevisionMapping(source=intent.result, result=intent.result),),
        proof_refs=claim.grant.proof_refs,
    )
    monkeypatch.setattr(reconcile, "_load", lambda *_, **__: view)
    monkeypatch.setattr(
        reconcile, "read_claim", lambda *_: None if case == "claim missing" else claim
    )

    def observe(repository, candidate):
        assert repository is view.repo and candidate == claim
        if case == "read error":
            raise OSError("reflog unavailable")
        return None if case == "effect missing" else proof

    def effective(*_):
        if case == "review unavailable":
            raise reconcile.ReviewUnavailable("superseded")
        return intent.review

    def retain(selected, observed, read):
        assert case == "publication pending" and selected is view
        assert observed == proof and read() == proof
        return (
            SimpleNamespace(
                command=CommandResult(
                    operation_id="observed",
                    local=LocalOutcome.COMPLETED,
                    publication=PublicationOutcome.PENDING,
                ),
                reason=None,
            ),
            observed,
        )

    monkeypatch.setattr(reconcile, "observed_proof", observe)
    monkeypatch.setattr(reconcile, "_fenced", lambda *_: False)
    monkeypatch.setattr(reconcile, "_effective", effective)
    monkeypatch.setattr(reconcile, "_retain_with_proof", retain)
    result = reconcile.reconcile_delivery(authority, intent)
    assert result.status == status and reason in result.reason
    if status == "historical" or case == "publication pending":
        assert result.proof == proof
    else:
        assert result.proof is None


@pytest.mark.parametrize(
    ("case", "error", "reason"),
    [
        (
            "ordinary proof unavailable",
            ValueError,
            "exact independently verified content",
        ),
        (
            "implementers unavailable",
            mutate.ReviewUnavailable,
            "exact implementing membership",
        ),
        (
            "approval drift",
            ValueError,
            "registered approval or deterministic result changed",
        ),
        (
            "wrong transformed result",
            ValueError,
            "registered approval or deterministic result changed",
        ),
        ("exact transformed result", None, None),
    ],
)
def test_managed_proposal_requires_independently_verified_or_reproduced_content(
    delivery_claim, transformed_claim, case, error, reason, monkeypatch
):
    intent = (
        delivery_claim.intent
        if case == "ordinary proof unavailable"
        else transformed_claim.intent
    )
    policy = SimpleNamespace(
        config=SimpleNamespace(
            review=SimpleNamespace(
                source=SimpleNamespace(independence="distinct-session"),
            )
        )
    )
    identities = object()
    observer = object()
    holder = Participant("fixture", "implementer", "provider")
    view = SimpleNamespace(
        repo=object(),
        attempt=SimpleNamespace(generation=intent.review.generation),
        state=object(),
        binding=SimpleNamespace(anchor=SimpleNamespace(store_uuid="anchored-store")),
        policy=policy,
        capsules={
            intent.review.review_id: (
                b"capsule",
                SimpleNamespace(identities=identities),
            )
        },
        authority=SimpleNamespace(
            ports=SimpleNamespace(transformation_approval=observer)
        ),
    )
    monkeypatch.setattr(
        mutate,
        "verify_integration",
        lambda *_: SimpleNamespace(proof=None, reason=None),
    )

    def participants(state, attempt, generation, *, authority_store):
        assert (state, attempt, generation, authority_store) == (
            view.state,
            view.attempt,
            view.attempt.generation,
            "anchored-store",
        )
        return None if case == "implementers unavailable" else (holder,)

    def approve(repo, inputs, plan, authority, port):
        assert (repo, inputs, plan, port) == (
            view.repo,
            intent.transformation.plan.inputs,
            intent.transformation.plan,
            observer,
        )
        assert (
            authority.implementations == (holder,)
            and authority.identities is identities
        )
        return object() if case == "approval drift" else intent.transformation

    def materialize(repo, inputs, approved):
        assert case != "approval drift" and (repo, inputs, approved) == (
            view.repo,
            intent.transformation.plan.inputs,
            intent.transformation,
        )
        return object() if case == "wrong transformed result" else intent.result

    monkeypatch.setattr(mutate, "implementation_participants", participants)
    monkeypatch.setattr(mutate, "approve_transformation", approve)
    monkeypatch.setattr(mutate, "materialize_transformation", materialize)
    if error is None:
        assert mutate._validate_expected(view, intent) is None
    else:
        with pytest.raises(error, match=reason):
            mutate._validate_expected(view, intent)


@pytest.fixture
def dispatch_basis(delivery_claim, monkeypatch):
    from aitm_core.models.common import StoreAnchor

    claim = delivery_claim
    intent = claim.intent
    planning = "refs/heads/planning"
    code = "refs/heads/policy"
    branch = "refs/heads/implementation"
    anchor = StoreAnchor(
        store_uuid="fixture",
        root_commit="9" * 40,
        code_default_ref=code,
        planning_ref=planning,
        planning_remote=None,
    )
    snapshot = SimpleNamespace(revision="7" * 40)
    binding = SimpleNamespace(branch=branch, identity=claim.binding)
    installation = SimpleNamespace(
        store=anchor, code_remote=None, policy_ref=lambda _: code
    )
    authority = SimpleNamespace(
        story=intent.review.story,
        workspace=SimpleNamespace(installation=installation, lock=nullcontext),
        require=lambda: binding,
        ports=SimpleNamespace(delivery_mutation_authority=lambda _: claim.grant),
    )
    repo = SimpleNamespace(
        ref=planning,
        tip=lambda: snapshot,
        read_tree=lambda revision: SimpleNamespace(
            revision=revision,
            tree=intent.result.tree,
        ),
    )
    refs = {
        code: claim.code_revision,
        intent.target.ref: intent.previous_target,
        branch: intent.review.reviewed.head,
    }
    monkeypatch.setattr(mutate, "target_tip", lambda _, name: refs.get(name))
    view = SimpleNamespace(
        authority=authority,
        snapshot=snapshot,
        binding=binding,
        repo=repo,
        attempt=SimpleNamespace(closed=False, clock_mode="review-stopped"),
        evidence=SimpleNamespace(facts={}),
        policy=SimpleNamespace(revision=claim.code_revision),
    )
    return view, claim, refs


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("closed attempt", "open review-stopped attempt"),
        ("snapshot drift", "snapshot or implementation lease changed"),
        ("policy drift", "local code policy changed"),
        ("tree drift", "admitted result tree changed"),
        ("expected target drift", "target or expected result changed"),
        ("authority revoked", "target mutation authority changed"),
        ("work ref moved", "reviewed work ref changed"),
        ("target moved", "literal target changed"),
        ("CAS lost", "expected-old target CAS did not succeed"),
    ],
)
def test_dispatch_rechecks_current_planning_refs_and_compare_and_swap(
    dispatch_basis, case, reason, monkeypatch
):
    view, claim, refs = dispatch_basis
    intent = claim.intent
    if case == "closed attempt":
        view.attempt.closed = True
    elif case == "snapshot drift":
        view.repo.tip = lambda: object()
    elif case == "policy drift":
        view.authority.workspace.installation.policy_ref = lambda _: None
    elif case == "tree drift":
        view.repo.read_tree = lambda revision: SimpleNamespace(
            revision=revision, tree="other-tree"
        )
    elif case == "work ref moved":
        refs[view.binding.branch] = "6" * 40
    elif case == "target moved":
        refs[intent.target.ref] = "6" * 40

    def gate(repository, ref, kind, *, delivery_validation):
        assert repository is view.repo and ref.name == intent.target.ref
        assert kind == mutate.RefMutationKind.DELIVERY

        def validate(before, candidate):
            if case == "expected target drift":
                before = SimpleNamespace(revision="9" * 40)
            delivery_validation(before, candidate)

        return nullcontext(validate)

    def update(*arguments):
        assert case == "CAS lost"
        assert arguments == (
            "update-ref",
            "--no-deref",
            "--create-reflog",
            "-m",
            f"aitm-managed-delivery:{intent.digest}",
            intent.target.ref,
            intent.result.commit,
            intent.previous_target,
        )
        return SimpleNamespace(returncode=1)

    view.repo._run = update
    monkeypatch.setattr(mutate, "ref_gate", gate)
    with pytest.raises(mutate.ValidationRejected, match=reason):
        mutate._dispatch(
            view, claim, lambda _: None if case == "authority revoked" else claim.grant
        )


@pytest.mark.parametrize(
    ("case", "status", "reason"),
    [
        ("foreign story", "refused", "belongs to another story"),
        ("unregistered hosted adapter", "pending", "registered hosted adapter"),
        ("review drift", "refused", "effective review authority is unavailable"),
        ("duplicate effect", "refused", "already owns a single-use delivery claim"),
        ("grant missing", "pending", "Explicit target mutation authority"),
        ("claim publication pending", "pending", "claim is not verified"),
        ("claim readback changed", "conflict", "admitted authority changed"),
        ("dispatch refused", "refused", "invalid claim bytes"),
        ("successful dispatch", "verified", None),
    ],
)
def test_execute_delivery_dispatches_only_a_verified_exact_new_claim(
    dispatch_basis, case, status, reason, monkeypatch
):
    view, claim, _ = dispatch_basis
    intent = claim.intent
    authority = view.authority
    installation = authority.workspace.installation
    if case == "foreign story":
        authority.story += 1
    elif case == "unregistered hosted adapter":
        installation.code_remote = "origin"
    elif case == "duplicate effect":
        view.evidence.facts["core.delivery.admitted"] = (
            SimpleNamespace(
                payload=SimpleNamespace(
                    attempt=intent.review.attempt, generation=intent.review.generation
                ),
            ),
        )
    elif case == "grant missing":
        authority.ports.delivery_mutation_authority = lambda _: None
    elif case == "claim publication pending":
        installation.store = installation.store.model_copy(
            update={"planning_remote": "origin"}
        )
    monkeypatch.setattr(mutate, "_load", lambda *_, **__: view)
    monkeypatch.setattr(
        mutate,
        "_effective",
        lambda *_: object() if case == "review drift" else intent.review,
    )
    monkeypatch.setattr(mutate, "_worktrees", lambda *_: ())
    monkeypatch.setattr(mutate, "_validate_expected", lambda *_: None)
    receipts = []
    readback = []

    def claim_read(_view, requested):
        assert requested == intent
        return None if not receipts or case == "claim readback changed" else claim

    def admit(_view, exact):
        assert exact == claim
        receipts.append(exact)
        return SimpleNamespace(
            command=CommandResult(
                operation_id=intent.operation,
                local=LocalOutcome.COMPLETED,
                publication=PublicationOutcome.PENDING
                if case == "claim publication pending"
                else PublicationOutcome.VERIFIED,
            ),
            snapshot=view.snapshot,
            reason=None,
        )

    def dispatch(current, authorized, provider):
        assert case in {"dispatch refused", "successful dispatch"}
        assert (
            current is view and authorized == claim and provider(intent) == claim.grant
        )
        if case == "dispatch refused":
            raise ValueError("invalid claim bytes")
        readback.append("delivered")

    monkeypatch.setattr(mutate, "read_claim", claim_read)
    monkeypatch.setattr(mutate, "_admit", admit)
    monkeypatch.setattr(mutate, "_dispatch", dispatch)
    monkeypatch.setattr(
        mutate, "_reconcile", lambda *_: reconcile.ManagedDeliveryResult("verified")
    )
    observed = mutate.execute_delivery(authority, intent)
    assert observed.status == status
    if reason is not None:
        assert reason in observed.reason
    assert bool(readback) == (case == "successful dispatch")
