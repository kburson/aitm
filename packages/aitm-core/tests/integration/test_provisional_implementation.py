"""Installed C16/C27 attachment to an originally unbound provisional attempt."""

from datetime import datetime
from hashlib import sha256
from json import dumps, loads

from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.operations import story_event_path
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.git_backend import _record_path
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c61 import (
    PLANNING,
    TARGET,
    _added,
    _coords,
    _rows,
    _write,
    cli,
)
from tests.integration.test_provisional_plan import (
    _start_and_clock,
    _story,
    accept_provisional_plan,
)

BRANCH = "refs/heads/provisional-existing-work"
NAMESPACE = "fixture"
PROVIDER = "recorded-session"


def _fingerprint(root, repo, workspace, scope, journal, plan):
    tip = repo.tip()
    root_state = state_directory(repo) / "bindings"
    authored = root / plan
    return (
        tip,
        repo.read_blobs(tip.tree, (journal, plan)),
        authored.read_bytes(),
        workspace.lookup(scope),
        {
            str(path.relative_to(root_state)): sha256(path.read_bytes()).hexdigest()
            for path in root_state.rglob("*")
            if path.is_file()
        },
        _code_refs(root),
        git(root, "symbolic-ref", "HEAD"),
    )


def _code_refs(root):
    refs = git(root, "for-each-ref", "--format=%(refname) %(objectname) %(symref)")
    return tuple(
        row.rstrip() for row in refs.splitlines() if row.split()[0] != PLANNING
    )


def _invoke(root, scratch, label, args):
    result, status = cli(root, *args)
    _write(
        scratch / f"{label}.json", dumps({"exit": status, "result": result}, indent=2)
    )
    return result, status


def _completed(root, scratch, label, args):
    result, status = _invoke(root, scratch, label, args)
    assert (status, result["local"], result["publication"]) == (
        0,
        "completed",
        "not-applicable",
    ), (args, result)
    return result


def _reconcile(story, holder, attempt):
    return (
        "attempt",
        "reconcile",
        "--story",
        story,
        *_coords(holder),
        "--attempt",
        attempt.started.attempt,
        "--attempt-generation",
        attempt.generation,
    )


def test_provisional_implementation_adoption(tmp_path, monkeypatch, policy_inputs):
    case = accept_provisional_plan(tmp_path, monkeypatch, policy_inputs)
    root, repo, story, plan_path = case.root, case.repo, case.story, case.path
    journal = story_event_path(story)
    installation, _ = _active_installation(repo)
    workspace = Workspace(installation)
    scope = StoryRef(story=story)
    planning = workspace.lookup(scope)
    assert planning.purpose == "planning"
    accepted_tip, accepted_raw, accepted_state = _story(repo, journal)
    attempt = current_attempt(accepted_state)
    plan = accepted_state.domains["lifecycle"].accepted_documents["plan"]
    policy = preflight_policy(installation).policy
    source = policy.revision, policy.tree
    assert plan.path == plan_path
    original_clock = _start_and_clock(accepted_raw)
    start, clock = _rows(b"".join(original_clock))
    before_branch = _code_refs(root)
    assert not any(row.startswith(BRANCH + " ") for row in before_branch)

    # The fixture's Git custodian provisions the literal ref separately from C16.
    git(
        root,
        "-c",
        "user.name=Fixture branch custodian",
        "-c",
        "user.email=branch-custodian@example.invalid",
        "branch",
        "--create-reflog",
        BRANCH.removeprefix("refs/heads/"),
        source[0],
    )
    assert repo.require_direct_ref(BRANCH) == source[0]
    assert git(root, "reflog", "-1", "--format=%gn <%ge>", BRANCH) == (
        "Fixture branch custodian <branch-custodian@example.invalid>"
    )
    refs = _code_refs(root)
    assert set(refs) == {*before_branch, f"{BRANCH} {source[0]}"}
    assert git(root, "symbolic-ref", "HEAD") == TARGET

    def observe():
        return _fingerprint(root, repo, workspace, scope, journal, plan_path)

    pristine = observe()
    current, status = _invoke(
        root, tmp_path, "planning-reconcile", _reconcile(story, planning, attempt)
    )
    assert (status, current["local"], current["publication"]) == (
        1,
        "refused",
        "not-applicable",
    )
    assert (
        "Reconciliation requires the current implementation binding."
        in current["evidence"]
    )
    assert observe() == pristine

    bind = (
        "bind",
        story,
        "--implementation",
        "--recover",
        planning.identity,
        "--generation",
        planning.generation,
        "--session",
        planning.session,
        "--session-namespace",
        NAMESPACE,
        "--session-provider",
        PROVIDER,
        "--attempt",
        attempt.started.attempt,
        "--branch",
        BRANCH,
        "--branch-mode",
        "existing",
        "--commit",
        source[0],
        "--tree",
        source[1],
        "--path",
        plan_path,
    )
    unexpected_ref = "refs/heads/provisional-unexpected"
    wrong = tuple(
        unexpected_ref
        if argument == BRANCH
        else "create"
        if argument == "existing"
        else argument
        for argument in bind
    )
    denied, status = _invoke(root, tmp_path, "wrong-bind", wrong)
    assert (status, denied["local"], denied["publication"]) == (
        2,
        "conflict",
        "not-applicable",
    ), denied
    assert observe() == pristine
    assert repo.try_read_exact_ref(unexpected_ref) is None

    bound = _completed(root, tmp_path, "adopt", bind)
    holder = Binding.model_validate_json(bound["evidence"][0])
    assert (holder.purpose, holder.generation, holder.attempt, holder.branch) == (
        "implementation",
        planning.generation + 1,
        attempt.started.attempt,
        BRANCH,
    )
    assert (holder.source.commit, holder.source.tree) == source
    assert (
        workspace.require(scope, holder.identity, holder.generation, holder.session)
        == holder
    )
    reserved_tip, reserved_raw, reserved_state = _story(repo, journal)
    assert current_attempt(reserved_state) == attempt
    assert _start_and_clock(reserved_raw) == original_clock
    (reservation,) = _added(accepted_raw, reserved_raw)
    assert reservation["type"] == "core.session.started"
    assert reservation["data"]["binding"] == holder.identity
    assert reservation["data"]["generation"] == holder.generation
    (plan_event,) = [
        row
        for row in _rows(accepted_raw)
        if row["type"] == "core.doc.accepted" and row["data"]["role"] == "plan"
    ]
    (retained,) = reserved_state.domains["evidence"].facts["core.session.started"]
    assert retained.envelope.id == reservation["id"]
    observed = retained.payload
    assert (
        observed.attempt,
        observed.session,
        observed.branch,
        observed.allowed_paths,
    ) == (
        attempt.started.attempt,
        planning.session,
        BRANCH,
        (plan_path,),
    )
    assert observed.implementation.source == holder.source
    assert observed.implementation.authority_store == installation.store.store_uuid
    pin = observed.implementation.provisional
    assert (
        pin.start_event,
        pin.attempt_generation,
        pin.prior_binding,
        pin.prior_generation,
    ) == (
        start["id"],
        attempt.generation,
        planning.identity,
        planning.generation,
    )
    assert (pin.authority_ref, pin.git_directory, pin.policy) == (
        PLANNING,
        holder.git_directory,
        policy.source.digest,
    )
    assert (
        pin.plan_event,
        pin.plan_path,
        pin.plan_generation,
        pin.plan_raw_digest,
        pin.plan_digest,
    ) == (
        plan_event["id"],
        plan_path,
        plan.plan_generation,
        plan.raw_digest,
        plan.canonical_digest,
    )
    assert (
        implementation_participants(
            reserved_state,
            attempt,
            holder.generation,
            authority_store=installation.store.store_uuid,
        )
        is None
    )
    claim_path = _record_path(reservation["operation_id"])
    claim = repo.read_blobs(reserved_tip.tree, (claim_path,))[claim_path]
    assert loads(claim)["command"]["operation_id"] == reservation["operation_id"]
    assert _code_refs(root) == refs and (root / plan_path).read_bytes() == pristine[2]

    pinned = observe()
    plan_file = root / plan_path
    plan_file.write_bytes(pristine[2] + b"New unauthorized authored scope.\n")
    try:
        edited = observe()
        pending_sync, status = _invoke(
            root,
            tmp_path,
            "unrelated-sync",
            ("sync", story, *_coords(holder), "--path", plan_path),
        )
        assert status != 0 and pending_sync["local"] != "completed", pending_sync
        assert observe() == edited
    finally:
        plan_file.write_bytes(pristine[2])
    assert observe() == pinned

    test_prepare = ("test", "prepare", story, *_coords(holder), "--offline")
    prepared, status = _invoke(root, tmp_path, "unrelated-test-prepare", test_prepare)
    assert status != 0 and prepared["local"] != "completed", prepared
    assert observe() == pinned
    assert not (state_directory(repo) / "verification" / "runs").exists()

    reconcile = _reconcile(story, holder, attempt)
    drift = git(
        root, "commit-tree", source[1], "-p", source[0], "-m", "Fixture ref drift"
    )
    git(root, "update-ref", BRANCH, drift, source[0])
    try:
        moved = observe()
        rejected, status = _invoke(root, tmp_path, "stale-reconcile", reconcile)
        assert status != 0 and rejected["local"] != "completed", rejected
        assert observe() == moved
    finally:
        git(root, "update-ref", BRANCH, source[0], drift)
    assert observe() == pinned

    attached = _completed(root, tmp_path, "reconciled", reconcile)
    final, raw, state = _story(repo, journal)
    (attachment,) = _added(reserved_raw, raw)
    assert (attachment["type"], attachment["operation_id"]) == (
        "core.attempt.reconciled",
        attached["operation_id"],
    )
    new = current_attempt(state)
    assert new.started == attempt.started and new.clocks == attempt.clocks
    assert (new.allowance_millis, new.used_millis, new.clock_mode) == (
        attempt.allowance_millis,
        attempt.used_millis,
        "active",
    )
    assert (new.binding, new.generation, new.plan_generation) == (
        holder.identity,
        holder.generation,
        plan.plan_generation,
    )
    assert new.source == holder.source and not new.executions
    assert new.initial_implementation_event == reservation["id"]
    assert new.activity_generations == (
        (attempt.generation, None),
        (holder.generation, holder.identity),
    )
    assert _start_and_clock(raw) == original_clock
    adoption = new.reconciliation.adoption
    assert (
        adoption.reservation_event,
        adoption.reservation_operation,
        adoption.generation,
    ) == (
        reservation["id"],
        reservation["operation_id"],
        holder.generation,
    )
    assert adoption.observed_at == datetime.fromisoformat(attachment["ts"])
    assert adoption.observed_at >= datetime.fromisoformat(reservation["ts"])
    participants = implementation_participants(
        state,
        new,
        holder.generation,
        authority_store=installation.store.store_uuid,
    )
    (author,) = participants
    assert (author.namespace, author.session, author.provider) == (
        NAMESPACE,
        holder.session,
        PROVIDER,
    )

    cold_scope = observe()
    repeated_bind = _completed(root, tmp_path, "bind-retry", bind)
    assert repeated_bind["operation_id"] == bound["operation_id"]
    assert Binding.model_validate_json(repeated_bind["evidence"][0]) == holder
    repeated_reconcile = _completed(root, tmp_path, "reconcile-retry", reconcile)
    assert repeated_reconcile["operation_id"] == attached["operation_id"]
    assert observe() == cold_scope
    assert _code_refs(root) == refs and git(root, "symbolic-ref", "HEAD") == TARGET
    assert repo.read_blobs(final.tree, (claim_path,))[claim_path] == claim
    assert (
        repo.read_blobs(final.tree, (_record_path(attached["operation_id"]),))[
            _record_path(attached["operation_id"])
        ]
        is not None
    )
    assert (root / plan_path).read_bytes() == pristine[2]

    _write(
        tmp_path / "adoption-proof.json",
        dumps(
            {
                "story": story,
                "branch": BRANCH,
                "code_refs": refs,
                "accepted": {
                    "commit": accepted_tip.revision,
                    "tree": accepted_tip.tree,
                    "plan": plan.model_dump(mode="json"),
                },
                "reserved": {
                    "commit": reserved_tip.revision,
                    "tree": reserved_tip.tree,
                    "event": reservation,
                },
                "reconciled": {
                    "commit": final.revision,
                    "tree": final.tree,
                    "event": attachment,
                },
                "source": holder.source.model_dump(mode="json"),
                "holder": holder.model_dump(mode="json"),
                "participant": {
                    "namespace": author.namespace,
                    "session": author.session,
                    "provider": author.provider,
                },
                "clock": clock,
                "start": start,
                "journal_sha256": sha256(raw).hexdigest(),
            },
            indent=2,
        ),
    )
