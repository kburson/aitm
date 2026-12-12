"""Exercise planning history and ref gates against seeded Git responses."""

import json
from contextlib import contextmanager
from dataclasses import replace
from hashlib import sha256

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
)
from aitm_core.services import ServicePorts, backend
from aitm_core.store.gate import (
    COOPERATIVE_LIMIT,
    RefIdentity,
    RefMutationKind,
    ref_gate,
)
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import Repository, UnknownTree
from aitm_core.store.state_filesystem import StateLockUnavailable
from aitm_core.store.validation import (
    validate_history,
)
from tests.support.c07 import DEFAULT
from tests.support.pickup import no_processes as no_processes
from tests.support.store_git_facts import REF
from tests.support.store_git_facts import git_facts as git_facts
from tests.support.store_git_facts import store as store

README = ".aitm/README.md"
OUTSIDE = "outside.txt"
OWNER = OperationOwner(actor=EventActor(kind="agent", harness="fixture"))


def allow_fixture(owner, change):
    assert owner == OWNER
    assert isinstance(change, RelatedWriteSet)
    return WriteAuthorization(allowed=True, origin=AuthorityOrigin.FIXTURE)


PORTS = ServicePorts(write_authorization=allow_fixture)


def operation(store_backend, snapshot, path, value=b"new"):
    current = store_backend.read(snapshot, (path,))[path]
    digest = sha256(current).hexdigest() if current is not None else None
    return Operation(
        operation_id=f"c06-{sha256(path.encode() + value).hexdigest()[:16]}",
        owner=OWNER,
        category=OperationCategory.NORMAL,
        policy_digest="a" * 64,
        intent=FinalizationIntent(
            kind="store.fixture", version=1, related_preconditions=(), payload=b"{}"
        ),
        change=RelatedWriteSet(
            read_set=(ReadExpectation(path=path, digest=digest),),
            writes=(BlobWrite(path=path, content=value),),
        ),
    )


def test_store_gate(store, tmp_path, monkeypatch):
    repo, anchor = store
    start = repo.tip()
    safe = backend(repo, anchor, ports=PORTS)
    good = safe.transact(operation(safe, start, README, b"# Planning data\n"), start)
    assert good.command.local == LocalOutcome.COMPLETED
    assert (
        validate_history(anchor, good.snapshot.revision, repository=repo).outcome
        == LocalOutcome.COMPLETED
    )

    bad = safe.transact(operation(safe, good.snapshot, OUTSIDE), good.snapshot)
    assert bad.command.local == LocalOutcome.INTEGRITY_ERROR
    assert OUTSIDE in bad.reason
    assert repo.tip() == good.snapshot

    proposed = repo.create_commit(good.snapshot, {OUTSIDE: b"invalid"}, "outside")
    config = tmp_path / "trusted-anchor.json"
    config.write_text(anchor.model_dump_json())
    with monkeypatch.context() as worktree:
        worktree.chdir(repo.root)
        run = CliRunner().invoke(
            build_cli(),
            [
                "--json",
                "planning",
                "validate",
                "--anchor",
                str(config),
                "--tip",
                proposed.revision,
            ],
        )
    assert run.exit_code == 3, run.output
    result = json.loads(run.stdout)
    assert result["local"] == "integrity-error"
    assert any(OUTSIDE in evidence for evidence in result["evidence"])
    assert repo.tip() == good.snapshot


@pytest.mark.parametrize(
    ("mode", "path"),
    [
        ("120000", README),
        ("160000", ".aitm/attachments/submodule"),
        ("100755", README),
    ],
)
def test_tree_rejects_non_data_objects(store, git_facts, mode, path):
    repo, anchor = store
    facts = git_facts.repositories[repo.root]
    raw = facts.refs[DEFAULT].encode() if mode == "160000" else b"text fixture"
    candidate = facts.seed(repo.tip(), {path: raw}, "Fixture")
    facts.modes[candidate.tree, path] = mode
    result = validate_history(anchor, candidate.revision, repository=repo)
    assert result.outcome == LocalOutcome.INTEGRITY_ERROR
    assert path in result.reason


def test_root_lineage_and_code_ancestry_guards(store, git_facts):
    repo, anchor = store
    start = repo.tip()
    facts = git_facts.repositories[repo.root]
    current_code = facts.refs[DEFAULT]
    assert (
        validate_history(anchor, current_code, repository=repo).reason
        == "code-ancestry"
    )

    valid = repo.create_commit(start, {README: b"ordinary"}, "valid")
    sibling = repo.create_commit(start, {README: b"other"}, "sibling")
    merged = facts.seed(repo.read_tree(valid.revision), {}, "Merge").revision
    facts.merge_parents[merged] = sibling.revision
    assert (
        validate_history(anchor, merged, repository=repo).outcome
        == LocalOutcome.INTEGRITY_ERROR
    )

    nonempty = facts.seed(
        None, facts.trees[valid.tree], "aitm-planning-root: v1"
    ).revision
    anchored_nonempty = anchor.model_copy(update={"root_commit": nonempty})
    assert (
        validate_history(anchored_nonempty, nonempty, repository=repo).reason
        == "nonempty-planning-root"
    )

    alien = facts.seed(None, {}, "other root").revision
    anchored_alien = anchor.model_copy(update={"root_commit": alien})
    assert (
        validate_history(anchored_alien, alien, repository=repo).reason
        == "planning-root-marker-missing"
    )
    assert (
        validate_history(anchor, alien, repository=repo).reason
        == "planning-root-mismatch"
    )


def test_repair_requires_the_explicit_verifier_slot(store):
    repo, anchor = store
    start = repo.tip()
    bad = repo.create_commit(start, {OUTSIDE: b"invalid"}, "invalid")
    repaired = repo.create_commit(
        bad,
        {
            OUTSIDE: None,
            ".aitm/repairs/fixture.json": b'{"schema":"aitm.forward-repair/v1"}',
        },
        "repair",
    )

    def unneeded_verifier(_anchor, _diagnosis, _candidate):
        pytest.fail("absent repair slot must remain absent")

    explicit = replace(
        ServicePorts(forward_repair_verifier=unneeded_verifier),
        forward_repair_verifier=None,
    )
    view = backend(repo, anchor, ports=explicit)
    result = validate_history(
        anchor,
        repaired.revision,
        repository=repo,
        forward_repair_verifier=explicit.forward_repair_verifier,
    )
    assert view.snapshot() == start
    assert result.outcome == LocalOutcome.UNAVAILABLE
    assert result.reason == "forward-repair-verifier-unavailable"
    assert result.first_invalid == bad.revision
    assert result.valid_prefix == start.revision


def test_checked_out_target_refuses_writes_but_review_ref_is_distinct(
    store, tmp_path, git_facts
):
    repo, anchor = store
    review = tmp_path / "review"
    facts = git_facts.repositories[repo.root]
    review_ref = "refs/heads/review"
    facts.refs[review_ref] = repo.tip().revision
    facts.set_checkout(review, review_ref)
    safe = backend(repo, anchor, ports=PORTS)
    start = safe.snapshot()
    result = safe.transact(operation(safe, start, README), start)
    assert result.command.local == LocalOutcome.COMPLETED

    planning = tmp_path / "planning"
    facts.set_checkout(planning, REF)
    locked = safe.snapshot()
    refused = safe.transact(operation(safe, locked, README, b"retry"), locked)
    assert refused.command.local == LocalOutcome.INTEGRITY_ERROR
    assert "checked out" in refused.reason
    assert COOPERATIVE_LIMIT in refused.reason
    assert safe.snapshot() == locked


def test_external_checkout_fences_publication_and_preserves_bytes(
    store, tmp_path, monkeypatch, git_facts
):
    repo, anchor = store
    safe = backend(repo, anchor, ports=PORTS)
    start = safe.snapshot()
    request = operation(safe, start, README)
    update = Repository.compare_and_swap
    checkout = tmp_path / "external"
    facts = git_facts.repositories[repo.root]
    index = facts.common / "worktrees" / "external" / "index"
    indexed = b"fixture index retaining staged user bytes"

    def checkout_during_cas(repository, new, expected):
        facts.set_checkout(checkout, REF)
        author = checkout / "user.txt"
        author.write_bytes(b"staged user bytes")
        index.parent.mkdir(parents=True)
        index.write_bytes(indexed)
        author.write_bytes(b"unsynced user bytes")
        return update(repository, new, expected)

    with monkeypatch.context() as race:
        race.setattr(Repository, "compare_and_swap", checkout_during_cas)
        result = safe.transact(request, start)

    observed = safe.snapshot()
    assert result.command.local == LocalOutcome.INTEGRITY_ERROR
    assert result.command.pending == ()
    assert result.snapshot == observed
    assert COOPERATIVE_LIMIT in result.reason
    assert observed != start
    assert index.read_bytes() == indexed
    assert (checkout / "user.txt").read_bytes() == b"unsynced user bytes"
    refs = {
        name: revision
        for name, revision in facts.refs.items()
        if name.startswith("refs/aitm/recovery/")
    }
    assert {name.rsplit("/", 1)[-1]: revision for name, revision in refs.items()} == {
        "old": start.revision,
        "observed": observed.revision,
    }
    with pytest.raises(ValidationRejected, match="fenced"):
        with ref_gate(repo, RefIdentity(REF), RefMutationKind.PLANNING):
            pytest.fail("fenced target cannot be admitted")


def test_delivery_validation_uses_its_own_content_check(store, git_facts):
    repo, _ = store
    start = repo.tip()
    ref = "refs/heads/candidate"
    git_facts.repositories[repo.root].refs[ref] = start.revision
    candidate = repo.create_commit(
        start, {OUTSIDE: b"ordinary delivery content"}, "source"
    )
    checks = []

    def planning_only(_tip):
        pytest.fail("delivery target must use the content check for its own lane")

    def delivery(before, after):
        checks.append((before, after))

    with ref_gate(
        repo,
        RefIdentity(ref),
        RefMutationKind.DELIVERY,
        planning_validation=planning_only,
        delivery_validation=delivery,
    ) as guard:
        guard(start, candidate)

    assert checks == [(start, candidate)]
    assert repo.tip() == start


def test_distinct_ref_purposes_share_the_clone_lock_and_check_under_it(
    store, git_facts
):
    repo, _ = store
    facts = git_facts.repositories[repo.root]
    alternate = "refs/heads/candidate"
    facts.refs[alternate] = repo.tip().revision
    custody = []

    class Filesystem:
        held = False

        @contextmanager
        def lock(self, path):
            assert not self.held
            self.held = True
            custody.append(("take", path))
            try:
                yield
            finally:
                custody.append(("release", path))
                self.held = False

        def exists(self, _path):
            assert self.held
            custody.append(("fence", None))
            return False

    filesystem = Filesystem()
    lock = facts.common / "aitm" / "ref-mutation.lock"
    for ref, purpose in (
        (REF, RefMutationKind.PLANNING),
        (alternate, RefMutationKind.DELIVERY),
    ):
        with ref_gate(repo, RefIdentity(ref), purpose, filesystem=filesystem) as gate:
            assert filesystem.held
            assert gate.before is not None and gate.before.revision == facts.refs[ref]
    assert custody == [("take", lock), ("fence", None), ("release", lock)] * 2


def test_no_advisory_lock_refuses_clone_mutation(store):
    repo, _ = store

    class Unavailable:
        def lock(self, _path):
            raise StateLockUnavailable("missing host primitive")

    with pytest.raises(ValidationRejected, match="clone lock is unavailable"):
        with ref_gate(
            repo, RefIdentity(REF), RefMutationKind.PLANNING, filesystem=Unavailable()
        ):
            pytest.fail("must hold the clone lock before mutation")


@pytest.mark.parametrize("corrupt", ["repair-receipt", "retained-record", "lineage"])
def test_reused_history_preserves_candidate_refusal(store, monkeypatch, corrupt):
    repo, anchor = store
    pin = (DEFAULT, repo.resolve_commit_ref(DEFAULT))
    full = backend(repo, anchor, ports=PORTS, code_pin=pin)
    start = repo.tip()
    first = full.transact(operation(full, start, README, b"initial"), start)
    assert first.command.local == LocalOutcome.COMPLETED
    before = first.snapshot
    repair = ".aitm/repairs/unexpected.json"
    record = f".aitm/operations/{sha256(first.command.operation_id.encode()).hexdigest()}.json"
    create_commit = Repository.create_commit
    commits = []

    def damage(repository, base, writes, operation_id):
        if corrupt == "repair-receipt":
            writes = {**writes, repair: b'{"schema":"aitm.forward-repair/v1"}'}
        elif corrupt == "retained-record":
            writes = {**writes, record: None}
        else:
            base = start
        result = create_commit(repository, base, writes, operation_id)
        commits.append(result)
        return result

    monkeypatch.setattr(Repository, "create_commit", damage)
    checks = []
    monkeypatch.setattr(
        Repository,
        "has_complete_history_objects",
        lambda _repository, revision: checks.append(revision) or True,
        raising=False,
    )
    request = operation(full, before, README, b"updated")
    expected = full.transact(request, before)
    assert expected.command.local == LocalOutcome.INTEGRITY_ERROR
    reused = backend(repo, anchor, ports=PORTS, code_pin=pin, reuse_native_prefix=True)
    actual = reused.transact(request, before)
    assert (actual.command.local, actual.reason) == (
        expected.command.local,
        expected.reason,
    )
    assert checks == ([] if corrupt == "lineage" else [commits[-1].revision])
    assert repo.tip() == before


def test_transaction_rechecks_history_after_recovering_an_existing_operation(
    store, monkeypatch
):
    from aitm_core.store import validation

    repo, anchor = store
    pin = (DEFAULT, repo.resolve_commit_ref(DEFAULT))
    target = backend(repo, anchor, ports=PORTS, code_pin=pin, reuse_native_prefix=True)
    root = repo.tip()
    request = operation(target, root, README, b"initial")
    first = target.transact(request, root)
    assert first.command.local == LocalOutcome.COMPLETED

    checked = []
    check_tree = validation._check_tree

    def observe(repository, anchor, base, candidate, old, new, **kwargs):
        checked.append(candidate.revision)
        return check_tree(repository, anchor, base, candidate, old, new, **kwargs)

    monkeypatch.setattr(validation, "_check_tree", observe)
    monkeypatch.setattr(Repository, "has_complete_history_objects", lambda *_: True)
    recovered = target.transact(request, root)
    assert recovered.command == first.command
    assert checked == [first.snapshot.revision]

    checked.clear()
    followup = operation(target, first.snapshot, README, b"updated")
    landed = target.transact(followup, first.snapshot)
    assert landed.command.local == LocalOutcome.COMPLETED
    assert checked == [first.snapshot.revision, landed.snapshot.revision]


@pytest.mark.parametrize("proof_gap", ["connectivity", "candidate-tree"])
def test_unavailable_connectivity_proof_runs_complete_candidate_validation(
    store, monkeypatch, proof_gap
):
    from aitm_core.store import validation

    repo, anchor = store
    pin = (DEFAULT, repo.resolve_commit_ref(DEFAULT))
    target = backend(repo, anchor, ports=PORTS, code_pin=pin, reuse_native_prefix=True)
    root = repo.tip()
    first = target.transact(operation(target, root, README, b"initial"), root)
    assert first.command.local == LocalOutcome.COMPLETED

    checked = []
    check_tree = validation._check_tree

    def observe(repository, anchor, base, candidate, old, new, **kwargs):
        checked.append(candidate.revision)
        return check_tree(repository, anchor, base, candidate, old, new, **kwargs)

    monkeypatch.setattr(validation, "_check_tree", observe)
    read_tree = Repository.read_tree
    incomplete = set()

    def connectivity(repository, revision):
        if proof_gap == "connectivity":
            return False
        incomplete.add(revision)
        return True

    def look_up(repository, revision):
        if revision in incomplete:
            incomplete.remove(revision)
            raise UnknownTree("candidate tree could not be reread")
        return read_tree(repository, revision)

    monkeypatch.setattr(Repository, "has_complete_history_objects", connectivity)
    monkeypatch.setattr(Repository, "read_tree", look_up)
    landed = target.transact(
        operation(target, first.snapshot, README, b"updated"), first.snapshot
    )
    assert landed.command.local == LocalOutcome.COMPLETED
    assert checked == [
        first.snapshot.revision,
        first.snapshot.revision,
        landed.snapshot.revision,
    ]
