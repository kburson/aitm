"""Exercise anchored refresh and durable continuity with seeded Git facts."""

import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from json import dumps, loads
from threading import Event
from uuid import uuid4

import pytest
from typer.testing import CliRunner

from aitm_core.cli import planning
from aitm_core.cli.app import build_cli
from aitm_core.config import resolve_policy
from aitm_core.models.common import LocalOutcome
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness, RefreshPolicy, cached_refs, refresh_refs
from aitm_core.store.validation import ValidationReport
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, configured_settings
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    WORKFLOW_BYTES,
    installation,
    settings_at,
)
from tests.support.c08 import RefreshRepository


@dataclass
class Topology:
    repo: RefreshRepository
    policy: RefreshPolicy
    genesis: str
    old_code: str

    @property
    def common(self):
        return self.repo.common

    def writer(self):
        return self.repo.refs[PLANNING]

    def tracking_refs(self):
        return {
            ref: tip
            for ref, tip in self.repo.refs.items()
            if ref.startswith("refs/remotes/")
        }

    def advance_planning(self, path=".aitm/README.md", content=b"planning-data"):
        return self.repo.publish(PLANNING_REMOTE, PLANNING, {path: content})


@pytest.fixture(autouse=True)
def no_processes():
    active = True

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch in C08: {event}")

    sys.addaudithook(guard)
    yield
    active = False


@pytest.fixture
def topology(tmp_path):
    repo = RefreshRepository(tmp_path / "local")
    genesis = repo.genesis.revision
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": configured_settings(genesis).encode(), WORKFLOW: WORKFLOW_BYTES},
        "policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote(CODE_REMOTE, DEFAULT)
    repo.anchor_remote(PLANNING_REMOTE, PLANNING)
    anchor = installation(repo, genesis)
    active = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    return Topology(repo, RefreshPolicy(active), genesis, code.revision)


def test_refreshes_anchored_code_and_planning_from_separate_exact_refs(topology):
    updated_code = topology.repo.publish(
        CODE_REMOTE,
        DEFAULT,
        {
            ".aitm.toml": configured_settings(topology.genesis)
            .replace("uv run pytest", "uv run ruff")
            .encode(),
        },
    )
    valid_planning = topology.advance_planning()
    repo = topology.repo
    repo.head = "refs/heads/story"
    repo.refs[repo.head] = repo.refs[DEFAULT]
    repo.checkouts[repo.root] = repo.head
    (repo.root / ".aitm.toml").write_text("story override")
    originals = topology.tracking_refs()
    fetch_head = topology.common / "FETCH_HEAD"
    fetch_head.write_bytes(b"unrelated caller fetch\n")

    result = refresh_refs(topology.policy)

    assert result.code_freshness is Freshness.FRESH
    assert (result.local.ref, result.local.remote, result.local.observed_commit) == (
        DEFAULT,
        CODE_REMOTE,
        updated_code,
    )
    assert result.shared.status is ContinuityStatus.VERIFIED
    assert result.shared.checkpoint == result.shared.valid_tip == valid_planning
    assert result.planning.observed_commit == topology.writer() == valid_planning
    assert (
        resolve_policy(topology.policy.installation, result).config.test.command
        == "uv run ruff"
    )
    assert repo.refs[DEFAULT] == topology.old_code
    assert topology.tracking_refs() == originals
    assert fetch_head.read_bytes() == b"unrelated caller fetch\n"
    assert (repo.root / ".aitm.toml").read_text() == "story override"

    # The next shared advance cannot reset unpublished work on the local
    # planning writer, even when both branches share the admitted frontier.
    unpublished = repo.create_commit(repo.tip(), {}, "unpublished").revision
    assert repo.compare_and_swap(unpublished, valid_planning)
    latest = topology.advance_planning(content=b"published data on the shared branch")
    divergent = refresh_refs(topology.policy)
    assert divergent.shared.status is ContinuityStatus.VERIFIED
    assert divergent.shared.local_diverged
    assert divergent.shared.checkpoint == divergent.shared.valid_tip == latest
    assert divergent.planning.observed_commit == topology.writer() == unpublished

    rejected_code = repo.publish(
        CODE_REMOTE, DEFAULT, {".aitm.toml": b"not a committed policy"}
    )
    assert rejected_code != updated_code
    refused = refresh_refs(topology.policy)
    assert refused.code_freshness is Freshness.FENCED
    assert refused.local.observed_commit == updated_code
    assert refused.planning.observed_commit == topology.writer() == unpublished
    assert refused.shared.fences_shared

    target = topology.policy.installation.validated_code_ref
    repo.symbolic[target] = DEFAULT
    invalid_cache = cached_refs(topology.policy)
    assert invalid_cache.code_freshness is Freshness.FENCED
    assert invalid_cache.local.observed_commit is None
    assert "must be direct" in invalid_cache.code_reason


def test_published_invalid_descendant_is_retained_as_checkpoint_without_moving_writer(
    topology,
):
    previous = topology.advance_planning()
    assert refresh_refs(topology.policy).shared.valid_tip == previous
    bad = topology.advance_planning("not-planning.py", b"not data")
    result = refresh_refs(topology.policy)
    assert result.shared.status is ContinuityStatus.QUARANTINED
    assert result.shared.checkpoint == bad
    assert result.shared.valid_tip == topology.writer() == previous
    assert result.recovery_ref is not None
    assert topology.repo.refs[result.recovery_ref] == bad
    cached = cached_refs(topology.policy)
    assert cached.shared.status is ContinuityStatus.QUARANTINED
    assert cached.shared.checkpoint == bad

    # C08 consumes C06's forward verifier without granting a repair
    # producer. The same exact candidate is held before the slot is supplied.
    repair_path = ".aitm/repairs/fixture.json"
    repair_bytes = b'{"schema":"aitm.repair/v1"}'
    repaired = topology.repo.publish(
        PLANNING_REMOTE, PLANNING, {"not-planning.py": None, repair_path: repair_bytes}
    )
    lacking_verifier = refresh_refs(topology.policy)
    assert lacking_verifier.shared.status is ContinuityStatus.QUARANTINED
    assert lacking_verifier.shared.checkpoint == repaired
    assert lacking_verifier.shared.valid_tip == topology.writer() == previous

    def verify_repair(anchor, diagnosed, candidate):
        assert anchor == topology.policy.installation.store
        assert diagnosed.bad_tip.revision == bad
        assert diagnosed.valid_prefix.revision == previous
        assert candidate.revision == repaired
        assert topology.policy.installation.repository.read_blobs(
            candidate.tree,
            (repair_path, "not-planning.py"),
        ) == {repair_path: repair_bytes, "not-planning.py": None}
        return ValidationReport(LocalOutcome.COMPLETED, candidate.revision)

    verified = refresh_refs(
        replace(topology.policy, forward_repair_verifier=verify_repair)
    )
    assert verified.shared.status is ContinuityStatus.VERIFIED
    assert (
        verified.shared.valid_tip
        == verified.shared.checkpoint
        == topology.writer()
        == repaired
    )

    # A forced unrelated root with a familiar trailer cannot reset the checkpoint.
    repo = topology.repo
    other = repo._commit(None, {}, "Unrelated root\n\naitm-planning-root: v1").revision
    repo.force_planning(PLANNING_REMOTE, other)
    unrelated = refresh_refs(topology.policy)
    assert unrelated.shared.status is ContinuityStatus.SIBLING
    assert unrelated.shared.checkpoint == repaired
    assert unrelated.shared.valid_tip == topology.writer() == repaired
    assert repo.refs[unrelated.recovery_ref] == other

    # Even a descendant of the retained checkpoint remains unusable if it
    # introduces the admitted code-default ancestry.
    repair = repo.read_tree(repaired)
    removals = dict.fromkeys(repo.trees[repair.tree])
    connected = repo.create_commit(repair, removals, "Contains code ancestry").revision
    repo.merge_parents[connected] = topology.old_code
    repo.force_planning(PLANNING_REMOTE, connected)
    unsafe = refresh_refs(topology.policy)
    assert (unsafe.shared.status, unsafe.shared.reason) == (
        ContinuityStatus.QUARANTINED,
        "code-ancestry",
    )
    assert unsafe.shared.checkpoint == connected
    assert unsafe.shared.valid_tip == topology.writer() == repaired
    assert repo.refs[unsafe.recovery_ref] == connected

    del repo.remotes[repo.routes[PLANNING_REMOTE]][PLANNING]
    deleted = refresh_refs(topology.policy)
    assert deleted.shared.status is ContinuityStatus.DELETED
    assert deleted.candidate.observed_commit is None
    assert deleted.shared.checkpoint == connected
    assert deleted.shared.valid_tip == topology.writer() == repaired


class Interrupted(RuntimeError):
    pass


def test_durable_append_failure_fences_before_writer_publication(topology, monkeypatch):
    class Journal:
        payload = None
        fail = False

        def exists(self, _path):
            return False

        def read(self, _path):
            if self.payload is None:
                raise FileNotFoundError
            return self.payload

        def append(self, _path, content):
            self.payload = (self.payload or b"") + content
            if self.fail:
                raise OSError("injected journal fsync failure")

    journal = Journal()
    monkeypatch.setattr(fetch, "STATE_FILESYSTEM", journal)
    previous = topology.advance_planning()
    assert refresh_refs(topology.policy).planning.observed_commit == previous
    earlier = journal.payload
    advanced = topology.advance_planning(content=b"fresh bytes")
    journal.fail = True

    result = refresh_refs(topology.policy)

    assert result.shared.fences_shared
    assert result.shared.valid_tip == previous
    assert "injected journal fsync failure" in result.shared.reason
    assert result.candidate.observed_commit == advanced
    assert topology.writer() == previous
    assert topology.repo.refs[result.recovery_ref] == advanced
    assert earlier and journal.payload.startswith(earlier)
    assert len(journal.payload.splitlines()) == len(earlier.splitlines()) + 1


@pytest.mark.parametrize("after_cas", [False, True])
def test_refresh_recovers_durable_journal_and_exact_ref_transition(
    topology, monkeypatch, after_cas
):
    previous = topology.advance_planning()
    assert refresh_refs(topology.policy).planning.observed_commit == previous
    advanced = topology.advance_planning(content=b"new planning-data")
    old_git = RefreshRepository._git

    def intercept(repository, *args, data=None):
        if (
            args == ("update-ref", "--stdin")
            and data is not None
            and f"update {PLANNING} {advanced} {previous}\n".encode() in data
        ):
            assert topology.writer() == previous
            if after_cas:
                old_git(repository, *args, data=data)
                assert topology.writer() == advanced
            raise Interrupted("leave the journal at the publication boundary")
        return old_git(repository, *args, data=data)

    with monkeypatch.context() as patch:
        patch.setattr(RefreshRepository, "_git", intercept)
        with pytest.raises(Interrupted, match="publication boundary"):
            refresh_refs(topology.policy)
    assert topology.writer() == (advanced if after_cas else previous)

    if not after_cas:
        # The unpublished journal tail can request replay, but its fields
        # cannot replace the retained established frontier.
        (journal,) = (topology.common / "aitm/continuity").glob("*.jsonl")
        original = journal.read_bytes()
        lines = original.splitlines(keepends=True)
        forged = loads(lines[-1])
        repo = topology.repo
        prior_tree = repo.read_tree(previous).tree
        sibling = repo.create_commit(
            repo.read_tree(topology.genesis), repo.trees[prior_tree], "sibling"
        ).revision
        forged["frontier"]["checkpoint"] = sibling
        forged["frontier"]["valid_tip"] = sibling
        forged["frontier"]["observation"]["observed_commit"] = sibling
        forged["writer_after"] = sibling
        forged["transport_ref"] = f"refs/aitm/candidates/planning-{uuid4().hex}"
        repo.refs[forged["transport_ref"]] = sibling
        journal.write_bytes(b"".join(lines[:-1]) + dumps(forged).encode() + b"\n")
        held = refresh_refs(topology.policy)
        assert held.shared.fences_shared
        assert "independent retained evidence" in held.shared.reason
        assert topology.writer() == previous
        journal.write_bytes(original)

    recovered = refresh_refs(topology.policy)
    assert recovered.shared.status is ContinuityStatus.VERIFIED
    assert recovered.shared.checkpoint == recovered.shared.valid_tip == advanced
    assert recovered.planning.observed_commit == topology.writer() == advanced

    (journal,) = (topology.common / "aitm/continuity").glob("*.jsonl")
    if after_cas:
        journal.unlink()
        diagnostic = "missing while retained refs exist"
    else:
        with journal.open("ab") as writer:
            writer.write(b'{"partially-written":')
        diagnostic = "partial record"

    later = topology.advance_planning(content=b"must remain unadmitted")
    assert later != advanced
    assert diagnostic in cached_refs(topology.policy).shared.reason
    fenced = refresh_refs(topology.policy)
    assert fenced.shared.fences_shared and diagnostic in fenced.shared.reason
    assert fenced.planning.observed_commit == topology.writer() == advanced


def test_out_of_band_checkout_after_precheck_fences_and_preserves_worktree(
    topology, monkeypatch, tmp_path
):
    previous = topology.advance_planning()
    assert refresh_refs(topology.policy).planning.observed_commit == previous
    advanced = topology.advance_planning(content=b"advanced planning-data")
    checkout = tmp_path / "interference"
    old_git = RefreshRepository._git

    def check_out_during_cas(repository, *args, data=None):
        if (
            args == ("update-ref", "--stdin")
            and data is not None
            and f"update {PLANNING} {advanced} {previous}\n".encode() in data
        ):
            assert topology.writer() == previous
            topology.repo.linked_worktree(checkout)
            (checkout / ".aitm").mkdir()
            (checkout / ".aitm/README.md").write_bytes(b"unsynced author edit")
            (checkout / "index").write_bytes(b"exact staged index fixture")
        return old_git(repository, *args, data=data)

    monkeypatch.setattr(RefreshRepository, "_git", check_out_during_cas)
    result = refresh_refs(topology.policy)
    assert result.shared.fences_shared
    assert "checkout" in result.shared.reason.lower()
    assert topology.writer() == advanced
    assert (checkout / ".aitm/README.md").read_bytes() == b"unsynced author edit"
    assert (checkout / "index").read_bytes() == b"exact staged index fixture"
    (receipt,) = (topology.common / "aitm/ref-fences").glob("*.json")
    fence = loads(receipt.read_bytes())
    assert fence["ref"] == PLANNING
    assert (fence["old"], fence["observed"], fence["candidate"]) == (
        previous,
        advanced,
        advanced,
    )
    assert fence["worktrees"] == [str(checkout)]
    old_ref, observed_ref = fence["recovery_refs"]
    assert old_ref.startswith("refs/aitm/recovery/checkout-") and old_ref.endswith(
        "/old"
    )
    assert observed_ref == old_ref.removesuffix("/old") + "/observed"
    assert topology.repo.refs[old_ref] == previous
    assert topology.repo.refs[observed_ref] == advanced
    assert cached_refs(topology.policy).shared.fences_shared


def test_refresh_discards_in_flight_candidate_after_other_refresh_admits_new_frontier(
    topology, monkeypatch
):
    first = topology.advance_planning()
    assert refresh_refs(topology.policy).planning.observed_commit == first
    stale = topology.advance_planning(content=b"will be superseded while fetching")
    captured = Event()
    resume = Event()
    old_run = RefreshRepository._run

    def delay_first_planning_fetch(repository, *args, data=None):
        result = old_run(repository, *args, data=data)
        if (
            "fetch" in args
            and args[-1].startswith(f"+{PLANNING}:")
            and not captured.is_set()
        ):
            captured.set()
            assert resume.wait(25), (
                "refresh was unable to run while the other fetch was in flight"
            )
        return result

    monkeypatch.setattr(RefreshRepository, "_run", delay_first_planning_fetch)
    with ThreadPoolExecutor(max_workers=2) as workers:
        delayed = workers.submit(refresh_refs, topology.policy)
        try:
            assert captured.wait(20)
            latest = topology.advance_planning(content=b"more recent shared data")
            admitted = workers.submit(refresh_refs, topology.policy).result(timeout=20)
            assert admitted.shared.status is ContinuityStatus.VERIFIED
            assert admitted.planning.observed_commit == latest
        finally:
            resume.set()
        replayed = delayed.result(timeout=20)

    assert replayed.shared.status is ContinuityStatus.VERIFIED
    assert replayed.planning.observed_commit == topology.writer() == latest
    (journal,) = (topology.common / "aitm/continuity").glob("*.jsonl")
    assert len(journal.read_bytes().splitlines()) == 2
    assert stale.encode() not in journal.read_bytes()


def test_installed_refresh_ignores_story_policy_and_reports_stale_code(
    tmp_path, monkeypatch
):
    repo = RefreshRepository(tmp_path / "local")
    genesis = repo.genesis.revision
    settings = settings_at(genesis).replace(
        'trunk = "trunk"', 'trunk = "hosted-code/trunk"'
    )
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": settings.encode(), WORKFLOW: WORKFLOW_BYTES},
        "anchored code policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote("hosted-code", DEFAULT)
    store = installation(repo, genesis).store
    anchor_path = tmp_path / "anchor.json"
    anchor_path.write_text(store.model_dump_json())
    descriptor = tmp_path / "installation.json"
    descriptor.write_text(
        dumps(
            {
                "bootstrap_source": "fixture-selected-default",
                "code_repository": "fixture-code",
                "planning_repository": "fixture-records",
                "code_remote": "hosted-code",
                "code_remote_ref": DEFAULT,
                "issuer": {
                    "backlog": "local",
                    "backlog_repository": "fixture-issues",
                    "numbering_namespace": "fixture-ids",
                },
            }
        )
    )

    checkout = repo.checkout(repo.root.with_name("story"), "refs/heads/story-edit")
    untrusted = b"this is deliberately not committed policy\n"
    working = checkout.root / ".aitm.toml"
    working.write_bytes(untrusted)
    story_code = checkout.create_commit(
        code, {".aitm.toml": untrusted}, "untrusted story edit"
    )
    checkout.refs[checkout.head] = story_code.revision

    def repository(path, ref):
        assert path == checkout.root and ref == PLANNING
        return checkout

    monkeypatch.setattr(planning, "Repository", repository)
    args = [
        "planning",
        "validate",
        "--json",
        "--anchor",
        str(anchor_path),
        "--repository",
        str(checkout.root),
    ]

    def run(*extra):
        result = CliRunner().invoke(build_cli(), [*args, *extra])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return result.exit_code, loads(result.stdout)

    fresh_status, fresh = run("--refresh", "--installation", str(descriptor))
    assert fresh_status == 0 and fresh["local"] == "completed", fresh
    assert any(
        f"Committed policy {code.revision}" in line for line in fresh["evidence"]
    )
    assert any("freshness: fresh" in line for line in fresh["evidence"])
    assert checkout.refs[PLANNING] == genesis

    checkout.routes["hosted-code"] = "memory:offline"
    cached_status, cached = run()
    assert cached_status == 0 and cached["local"] == "completed", cached

    stale_status, stale = run("--refresh", "--installation", str(descriptor))
    assert stale_status == 4 and stale["publication"] == "pending", stale
    assert any("freshness: stale" in line for line in stale["evidence"])
    assert any(
        f"Committed policy {code.revision}" in line for line in stale["evidence"]
    )
    assert working.read_bytes() == untrusted
    assert checkout.refs[DEFAULT] == code.revision
    assert checkout.refs[PLANNING] == genesis
