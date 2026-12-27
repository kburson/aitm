"""Check fresh adoption histories and migration ref conditions with isolated ports."""

import json
from types import SimpleNamespace

import pytest

from aitm_core.migration import apply as builder
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import LegacyRoot
from aitm_core.store.fetch import RefreshPolicy, _code_pin, _ContinuityStore
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.refs import GitRefAdapter, RefIdentity, RefUpdate
from aitm_core.store.validation import classify_planning_path, validate_history
from tests.support.pickup import no_processes as no_processes
from tests.support.store_git_facts import git_facts as git_facts
from tests.support.store_git_facts import store as store
from tests.unit.test_git_adapter_contract import git_process as git_process

RECEIPT = ".aitm/migration-receipt.json"
README = ".aitm/README.md"
CODE = RefIdentity("refs/heads/trunk")
PLANNING = RefIdentity("refs/heads/planning")
BEFORE, AFTER, CODE_TIP = ("a" * 40, "b" * 40, "c" * 40)


@pytest.fixture
def adoption(store, git_facts, monkeypatch):
    repo, installed = store
    facts = git_facts.repositories[repo.root]
    root = facts.seed(None, {"README.md": b"Legacy introduction"}, "Legacy root")
    approved = facts.seed(root, {"README.md": b"Approved legacy content"}, "Approved")
    anchor = installed.model_copy(update={"root_commit": root.revision})
    commitment = LegacyRoot(
        root_commit=root.revision,
        approved_tip=approved.revision,
        adapter_version="v0",
        allowed_deviations=("legacy-root-readme",),
    )
    admitted = facts.refs[CODE.name]
    receipt = json.dumps(
        {
            "schema": "aitm.migration-receipt/v1",
            "input_tip": approved.revision,
            "approved_prefix": approved.revision,
            "declaration_hash": "a" * 64,
            "adapter": "v0",
            "deviations": ["legacy-root-readme"],
            "input_hashes": {"README.md": "b" * 64},
            "payload_tree_hash": "c" * 64,
            "code_revision": admitted,
            "workflow_digest": "d" * 64,
            "migration_id": "adoption-fixture",
        }
    ).encode()
    files = {"README.md": None, README: b"Approved legacy content", RECEIPT: receipt}
    cutover = facts.seed(approved, files, "Verified adoption")

    # Replace the deterministic recomputation boundary with a pinned independent
    # answer so these tests exercise history routing without rebuilding the corpus.
    def committed(selected_repo, selected_anchor, selected_code):
        assert selected_repo is repo
        assert selected_anchor == anchor
        assert selected_code == admitted
        return commitment

    def validate(
        selected_repo, selected_anchor, selected_code, selected_tip, candidate
    ):
        committed(selected_repo, selected_anchor, selected_code)
        assert selected_tip == approved.revision
        if (candidate.revision, candidate.tree) != (cutover.revision, cutover.tree):
            raise ValueError("migration candidate disagrees with pinned result")

    monkeypatch.setattr(builder, "configured_legacy_root", committed)
    monkeypatch.setattr(builder, "validate_cutover_snapshot", validate)
    return repo, anchor, facts, root, approved, cutover


def test_refresh_keeps_branch_identity_and_the_admitted_revision(adoption):
    repo, anchor, facts, _, _, cutover = adoption
    installation = SimpleNamespace(
        repository=repo, store=anchor, planning_repository="fixture"
    )
    continuity = _ContinuityStore(RefreshPolicy(installation))
    admitted = facts.refs[CODE.name]
    pin = _code_pin(repo, admitted)
    advanced = facts.seed(facts.commits[admitted], {"code.txt": b"later"}, "Advance")
    facts.refs[CODE.name] = advanced.revision

    def validate():
        return continuity.validate(cutover.revision, admitted).outcome

    assert validate() == LocalOutcome.UNAVAILABLE
    facts.refs[pin] = advanced.revision
    assert validate() == LocalOutcome.UNAVAILABLE
    facts.refs[pin] = admitted
    assert validate() == LocalOutcome.COMPLETED


def test_verified_cutover_is_followed_by_ordinary_v1_history(adoption):
    repo, anchor, facts, _, _, cutover = adoption
    following = facts.seed(cutover, {README: b"Current planning docs"}, "Normal edit")

    for snapshot in (cutover, following):
        report = validate_history(anchor, snapshot.revision, repository=repo)
        assert report.outcome == LocalOutcome.COMPLETED
        assert report.valid_prefix == snapshot.revision


def test_recognized_legacy_prefix_is_unavailable_for_ordinary_writes(adoption):
    repo, anchor, _, root, approved, _ = adoption

    for snapshot in (root, approved):
        report = validate_history(anchor, snapshot.revision, repository=repo)
        assert report.outcome == LocalOutcome.UNAVAILABLE
        assert report.valid_prefix is None


def test_unapproved_legacy_prefix_cannot_become_the_basis_for_cutover(adoption):
    repo, anchor, facts, root, _, cutover = adoption
    fork = facts.seed(root, {"README.md": b"Unapproved legacy revision"}, "Changed")
    candidate = facts.seed(fork, facts.trees[cutover.tree], "Forged adoption")
    report = validate_history(anchor, candidate.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.first_invalid == fork.revision
    assert report.valid_prefix is None


def test_an_extra_legacy_commit_cannot_move_the_required_cutover(adoption):
    repo, anchor, facts, _, approved, cutover = adoption
    extra = facts.seed(approved, {"README.md": b"Late legacy change"}, "Extra")
    candidate = facts.seed(extra, facts.trees[cutover.tree], "Late adoption")
    report = validate_history(anchor, candidate.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.first_invalid == extra.revision
    assert report.valid_prefix is None


def test_legacy_prefix_checks_real_commit_header_parents(adoption, monkeypatch):
    repo, anchor, facts, _, approved, cutover = adoption
    original = Repository.commit_header_parents

    def header(selected, revision):
        parents = original(selected, revision)
        if revision == approved.revision:
            return (*parents, facts.refs[CODE.name])
        return parents

    monkeypatch.setattr(Repository, "commit_header_parents", header)
    report = validate_history(anchor, cutover.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.first_invalid == approved.revision
    assert report.valid_prefix is None


@pytest.mark.parametrize("receipt", [None, b'{"schema":"aitm.other/v1"}'])
def test_cutover_is_checked_as_a_complete_typed_v1_tree(adoption, receipt, monkeypatch):
    repo, anchor, facts, _, approved, cutover = adoption
    monkeypatch.setattr(builder, "validate_cutover_snapshot", lambda *_: None)
    writes = {README: facts.trees[cutover.tree][README], "README.md": None}
    if receipt is not None:
        writes[RECEIPT] = receipt
    malformed = facts.seed(
        approved,
        writes,
        "Cutover with invalid receipt",
    )
    report = validate_history(anchor, malformed.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.first_invalid == malformed.revision
    assert report.valid_prefix is None


@pytest.mark.parametrize("changed", [None, b"replacement"])
def test_receipt_is_retained_after_the_verified_cutover(adoption, changed):
    repo, anchor, facts, _, _, cutover = adoption
    candidate = facts.seed(cutover, {RECEIPT: changed}, "Change migration receipt")
    report = validate_history(anchor, candidate.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.valid_prefix == cutover.revision
    assert report.first_invalid == candidate.revision


def test_migration_receipt_has_a_dedicated_core_path():
    assert classify_planning_path(RECEIPT) == "migration-receipt"
    with pytest.raises(ValueError):
        classify_planning_path(RECEIPT + "/nested.json")


def test_native_planning_cannot_gain_a_migration_receipt(adoption, store):
    repo, native = store
    _, _, facts, _, _, cutover = adoption
    candidate = facts.seed(
        facts.genesis,
        {RECEIPT: facts.trees[cutover.tree][RECEIPT]},
        "Retroactive migration receipt",
    )
    report = validate_history(native, candidate.revision, repository=repo)

    assert report.outcome == LocalOutcome.INTEGRITY_ERROR
    assert report.valid_prefix == native.root_commit
    assert report.first_invalid == candidate.revision


def test_code_verification_shares_the_native_planning_transaction(git_process):
    repo, calls, respond = git_process
    respond((128, b"", b"code default changed before prepare"))
    with pytest.raises(GitCommandError, match="code default changed before prepare"):
        GitRefAdapter(repo).apply_transaction(
            (RefUpdate(PLANNING, AFTER, BEFORE),), verifications=((CODE, CODE_TIP),)
        )

    ((argv, options),) = calls
    assert argv[3:] == ("update-ref", "--stdin")
    assert (
        options["input"]
        == (
            f"start\noption no-deref\nupdate {PLANNING.name} {AFTER} {BEFORE}\n"
            f"option no-deref\nverify {CODE.name} {CODE_TIP}\nprepare\ncommit\n"
        ).encode()
    )


@pytest.mark.parametrize(
    "verifications",
    [
        ((PLANNING, CODE_TIP),),
        ((CODE, CODE_TIP), (CODE, BEFORE)),
        ((CODE, "0" * 40),),
    ],
)
def test_invalid_read_conditions_do_not_reach_git(git_process, verifications):
    repo, calls, _ = git_process

    with pytest.raises(ValueError):
        GitRefAdapter(repo).apply_transaction(
            (RefUpdate(PLANNING, AFTER, BEFORE),), verifications=verifications
        )
    assert calls == []
