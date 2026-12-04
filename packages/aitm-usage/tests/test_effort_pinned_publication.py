"""End-to-end boundaries for frozen report publication and the #181 Cost intake."""

import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from publication_git_fixture import COMMIT_TIME
from publication_git_fixture import publication_git as publication_git

PROJECT = "526d9fbd-6e2d-4535-8dd1-2a5daa6d60e7"
STORY = 458
STORY_ROOT = ".aitm/stories/004/458"
START = "2026-11-25T16:00:00Z"
END = "2026-11-25T17:00:00Z"
CUTOFF = "2026-11-25T18:00:00Z"
RECORDED = "2026-11-25T19:00:00Z"
BASIS = "standard-api-equivalent"
REPO_ROOT = Path(__file__).resolve().parents[3]


def raw(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def timing_registration(story):
    batch = "independent-timing"
    value = {
        "schema": "aitm.story-timing-receipt/v1",
        "project": "aitm",
        "subject": STORY,
        "batch": batch,
        "recorded_at_utc": RECORDED,
        "source": {"ref": "manual:independent-fixture"},
        "observations": [
            {
                "observation_id": "independent.turn-1",
                "actor": "agent-1",
                "turn": "turn-1",
                "phase": "implement",
                "role": "implementer",
                "attempt": "attempt-1",
                "kind": "agent-turn",
                "coverage": "complete",
                "basis": "verified-turn-boundaries",
                "start_utc": START,
                "end_utc": "2026-11-25T16:01:00Z",
            }
        ],
    }
    path = f"attachments/timing/{batch}-{STORY}.json"
    payload = raw(value)
    destination = story / path
    destination.parent.mkdir(parents=True)
    destination.write_bytes(payload)
    return registration_event(path, payload, "story-timing-receipt")


def registration_event(path, payload, kind):
    return {
        "v": 0,
        "type": "core.evidence.recorded",
        "ts": RECORDED,
        "story": STORY,
        "actor": {"kind": "agent", "on-behalf-of": "operator-1"},
        "provenance": {"route": "manual-bootstrap", "runtime_transition": False},
        "data": {
            "kind": kind,
            "path": path,
            "scope": {"project": "aitm", "story": STORY},
            "sha256": hashlib.sha256(payload).hexdigest(),
        },
    }


@pytest.fixture
def repo_pair(publication_git):
    git = publication_git
    work = git.checkout("checkout")
    checkout = work.root
    story = checkout / STORY_ROOT
    story.mkdir(parents=True)
    (story / "story.md").write_text(
        '---\nschema: "aitm.story/v0"\nid: 458\ntitle: "Pinned fixture"\n'
        'state: "develop"\nparent: null\nchildren: []\n'
        f'updated: "{START}"\nestimate: {{}}\n---\n\nBody\n',
        encoding="utf-8",
    )
    (story / "events.jsonl").write_bytes(raw(timing_registration(story)) + b"\n")
    pin = git.commit(work, "planning fixture")
    git.push(work)
    return work, git, pin


def envelope(pin, *, complete=True, coverage_override=None):
    from aitm_usage.effort.pinned_report import freeze_report

    identity = "1" * 64
    window = {
        "window_start_utc": START,
        "window_end_utc": END,
        "cutoff_utc": CUTOFF,
    }
    manifest = {
        "project": PROJECT,
        "story": STORY,
        "planning_commit": pin,
        "rate_sha256": "b" * 64,
        "window": window,
        "inputs": {
            "receipts": [
                {
                    "path": f"{STORY_ROOT}/attachments/effort/session/{identity}-r1.json",
                    "sha256": "2" * 64,
                    "identity": identity,
                    "revision": 1,
                }
            ],
            "excluded": [],
            "coverage": [],
            "timing": [],
            "registration": None,
        },
    }
    summary = {
        "tokens": {"cached_input": 25, "new_input": 100, "output": 30},
        "api_estimate_usd": "0.0095",
        "cost_eligible": complete,
        "cost_hold_reasons": [] if complete else ["coverage-open"],
        "api_price_basis": BASIS,
        "api_estimate_coverage": {"known_turns": 1, "status": "complete"},
        "turns": [
            {
                "attempt": "3" * 64,
                "identity": identity,
                "revision": 1,
                "provider": "codex",
                "role": "worker",
                "model": "gpt-5.6-sol",
                "time_basis": "native",
                "started_at": START,
                "ended_at": "2026-11-25T16:01:00Z",
                "usage_scope": "bounded",
                "coverage": "complete",
                "outcome": "completed",
                "native_duration_us": 60_000_000,
                "tokens": {"cached_input": 25, "new_input": 100, "output": 30},
                "api_estimate_usd": "0.0095",
                "api_estimate_gap": None,
                "exclusion": None,
            }
        ],
        "token_coverage": {
            key: {"known_turns": 1, "status": "complete"}
            for key in ("cached_input", "new_input", "output")
        },
        "coverage": {
            "admission": "closed" if complete else "open",
            "expected_turns": 1 if complete else None,
            "measured_turns": 1,
            "sampled_attempts": 1,
            "pending": 0,
            "unattributed": 0,
            "missing": 0,
            "unavailable": 0,
            "withdrawn": 0,
            "disputed": 0,
            **(coverage_override or {}),
        },
    }
    return freeze_report(manifest, summary)


def selector_and_proof(data, artifact_commit):
    report = json.loads(data)
    selector = {
        "project": "aitm",
        "report_id": report["report_id"],
        "rate_card": "b" * 64,
        "pricing_basis": BASIS,
        "window_start_utc": START,
        "window_end_utc": END,
        "cutoff_utc": CUTOFF,
    }
    proof = {
        "operator_ref": "operator-1",
        "verified_at_utc": RECORDED,
        "source_report_id": report["report_id"],
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "verified_story": STORY,
        "project_uuid": PROJECT,
        "artifact_commit": artifact_commit,
        "selector": selector.copy(),
    }
    return selector, proof


def test_publication_replay_keeps_original_artifact_and_local_worktree(repo_pair):
    from aitm_usage.effort.pinned_publication import publish_pinned_report
    from aitm_usage.effort.pinned_report import report_path

    work, git, pin = repo_pair
    checkout, remote = work.root, git.remote
    data = envelope(pin)
    (checkout / "private-local.txt").write_bytes(b"PRIVATE-PROMPT-SENTINEL")
    before = work.caller_state()
    report_id, artifact = publish_pinned_report(checkout, str(remote), data)
    path = report_path(STORY, report_id)
    assert git.read(artifact, path) == data
    assert git.tip == artifact
    assert git.changed_paths(artifact) == [path]
    assert work.caller_state() == before
    assert work.branch == "work"
    assert work.head == pin
    assert not work.refs
    _assert_registration_readback(work, git, pin, data, report_id, artifact)


def test_publication_conflict_holds_without_overwriting():
    from aitm_usage.effort import pinned_publication as publication
    from aitm_usage.effort.pinned_report import report_path
    from aitm_usage.effort.session_publication import (
        GitReceiptPublisher,
        PublicationHold,
    )

    repo = Path("/fixture/planning")
    data = envelope("1" * 40)
    path = report_path(STORY, json.loads(data)["report_id"])
    conflicted = data[:-1] + b" "
    queries = []

    def run(command, *, env, **_):
        assert command[:3] == ["git", "-C", str(repo)]
        assert env["GIT_ALLOW_PROTOCOL"] == "file:https:ssh"
        assert "GIT_NO_LAZY_FETCH" not in env
        args = tuple(command[3:])
        assert args[0] == "cat-file" and args[-1] == "old-blob"
        queries.append(args)
        payload = str(len(conflicted)).encode() if args[1] == "-s" else conflicted
        return subprocess.CompletedProcess(command, 0, payload, b"")

    tree = SimpleNamespace(
        git=GitReceiptPublisher(repo, run=run),
        entry=lambda name: (b"100644", "old-blob") if name == path else None,
    )
    with pytest.raises(PublicationHold, match="conflicting immutable"):
        publication._require_bytes(tree, path, data, "conflicting immutable")
    assert queries == [("cat-file", "-s", "old-blob"), ("cat-file", "blob", "old-blob")]


def test_report_artifact_read_preserves_16_mib_bound():
    from aitm_usage.effort import pinned_publication as publication
    from aitm_usage.effort.session_publication import (
        GitReceiptPublisher,
        PublicationHold,
    )

    raw = b"x" * (16 * 1024 * 1024)
    reads = []

    def run(command, **_):
        operation = command[-2]
        reads.append(operation)
        payload = str(len(raw)).encode() if operation == "-s" else raw
        return subprocess.CompletedProcess(command, 0, payload, b"")

    tree = SimpleNamespace(
        git=GitReceiptPublisher(Path("/fixture/planning"), run=run),
        entry=lambda _: (b"100644", "report-blob"),
    )
    publication._require_bytes(tree, "report", raw, "mismatched report bytes")
    assert reads == ["-s", "blob"]
    reads.clear()
    raw += b"x"
    with pytest.raises(PublicationHold, match="mismatched report bytes"):
        publication._require_bytes(tree, "report", raw, "mismatched report bytes")
    assert reads == ["-s"]


def test_publication_holds_if_an_immutable_report_was_removed(repo_pair):
    from aitm_usage.effort.pinned_publication import publish_pinned_report
    from aitm_usage.effort.pinned_report import report_path
    from aitm_usage.effort.session_publication import PublicationHold

    work, git, pin = repo_pair
    checkout, remote = work.root, git.remote
    data = envelope(pin)
    report_id, artifact = publish_pinned_report(checkout, str(remote), data)
    git.reset(work, artifact)
    target = checkout / report_path(STORY, report_id)
    target.unlink()
    removed = git.commit(work, "outside writer removes the report")
    git.push(work)
    with pytest.raises(PublicationHold, match="conflicting immutable report history"):
        publish_pinned_report(checkout, str(remote), data)
    assert git.tip == removed

    alternate = envelope(pin, complete=False)
    other_path = report_path(STORY, json.loads(alternate)["report_id"])
    other = checkout / other_path
    other.write_bytes(b"conflict")
    conflicting = git.commit(work, "conflicting report")
    git.push(work)
    with pytest.raises(PublicationHold, match="conflicting immutable"):
        publish_pinned_report(checkout, str(remote), alternate)
    assert git.tip == conflicting
    assert git.read(conflicting, other_path) == b"conflict"


def test_publication_refreshes_stale_remote_and_keeps_lost_ack_replay_stable(
    repo_pair, monkeypatch
):
    from aitm_usage.effort import pinned_publication as publication
    from aitm_usage.effort import session_publication

    work, git, pin = repo_pair
    checkout, remote = work.root, git.remote
    newer = git.checkout("newer")
    unrelated = newer.root / "unrelated.md"
    unrelated.write_text("later\n", encoding="utf-8")
    newer_tip = git.commit(newer, "independent planning change")
    run = session_publication.subprocess.run
    attempts = []

    def intervening_push(command, **options):
        if command[3] != "push":
            return run(command, **options)
        if not attempts:
            git.push(newer)
        attempts.append(command[-1])
        result = run(command, **options)
        if result.returncode == 0:
            return subprocess.CompletedProcess(result.args, 124, b"", b"lost ack")
        return result

    monkeypatch.setattr(session_publication.subprocess, "run", intervening_push)
    data = envelope(pin)
    first = publication.publish_pinned_report(checkout, str(remote), data)
    assert len(attempts) == 2
    assert git.commits[first[1]].parent == newer_tip
    assert git.tip == first[1]
    git.reset(newer, git.tip)
    unrelated.write_text("still later\n", encoding="utf-8")
    later = git.commit(newer, "another unrelated change")
    git.push(newer)
    assert publication.publish_pinned_report(checkout, str(remote), data) == first
    assert git.tip == later
    assert git.read(first[1], "unrelated.md") == b"later\n"
    assert git.read(later, "unrelated.md") == b"still later\n"


def test_report_fetch_keeps_named_origin_transport_and_effective_url_checks():
    from aitm_usage.effort.session_publication import (
        GitReceiptPublisher,
        PublicationHold,
    )

    repo = Path("/fixture/planning")
    remote = "/fixture/authorized planning.git"
    private = "refs/aitm/pinned-report-publication/fixture"
    tip = "a" * 40
    calls = []
    push_url = ("remote", "get-url", "--push", "--all", "origin")
    fetch = (
        "fetch",
        "--no-tags",
        "--no-write-fetch-head",
        "--no-auto-maintenance",
        "--refmap=",
        "origin",
        f"refs/heads/planning:{private}",
    )
    responses = {
        ("remote", "get-url", "--all", "origin"): (0, f"{remote}\n".encode()),
        push_url: (0, f"{remote}\n".encode()),
        fetch: (0, b""),
        ("rev-parse", "--verify", f"{private}^{{commit}}"): (0, f"{tip}\n".encode()),
        ("update-ref", "-d", private): (1, b""),
    }

    def run(command, *, env, **_):
        assert command[:3] == ["git", "-C", str(repo)]
        assert env["GIT_ALLOW_PROTOCOL"] == "file:https:ssh"
        assert "GIT_NO_LAZY_FETCH" not in env
        args = tuple(command[3:])
        calls.append(args)
        status, output = responses[args]
        return subprocess.CompletedProcess(command, status, output, b"inert detail")

    adapter = GitReceiptPublisher(repo, run=run)
    assert adapter.fetch_report_tip(remote, private) == tip
    adapter.remove_report_fetch_ref(private)
    assert calls == list(responses)

    calls.clear()
    responses[fetch] = (1, b"")
    assert adapter.fetch_report_tip(remote, private) is None
    assert calls == list(responses)[:3]

    calls.clear()
    responses[push_url] = (0, b"/fixture/other.git\n")
    with pytest.raises(PublicationHold, match="remote does not match origin"):
        adapter.fetch_report_tip(remote, private)
    assert calls == list(responses)[:2]


def test_report_push_uses_named_origin_with_exact_expected_tip():
    from aitm_usage.effort.session_publication import (
        GitReceiptPublisher,
        PublicationHold,
        _StagedReceiptCommit,
    )

    repo = Path("/fixture/planning")
    remote = "/fixture/authorized planning.git"
    tip, revision = "a" * 40, "b" * 40
    calls = []
    push_url = ("remote", "get-url", "--push", "--all", "origin")
    push = (
        "push",
        "--porcelain",
        f"--force-with-lease=refs/heads/planning:{tip}",
        "origin",
        f"{revision}:refs/heads/planning",
    )
    results = {
        ("remote", "get-url", "--all", "origin"): (0, f"{remote}\n".encode()),
        push_url: (0, f"{remote}\n".encode()),
        push: (124, b""),
    }

    def run(command, *, env, **_):
        assert command[:3] == ["git", "-C", str(repo)]
        assert env["GIT_ALLOW_PROTOCOL"] == "file:https:ssh"
        args = tuple(command[3:])
        calls.append(args)
        status, output = results[args]
        return subprocess.CompletedProcess(command, status, output, b"inert detail")

    adapter = GitReceiptPublisher(repo, run=run)
    staged = _StagedReceiptCommit(revision, tip)
    assert adapter.push_report(remote, staged) is None
    assert calls == list(results)

    calls.clear()
    results[push_url] = (0, b"/fixture/unapproved.git\n")
    with pytest.raises(PublicationHold, match="remote does not match origin"):
        adapter.push_report(remote, staged)
    assert calls == list(results)[:2]


def test_publication_does_not_resurrect_commits_after_remote_rewind(
    repo_pair, monkeypatch
):
    from aitm_usage.effort import pinned_publication as publication
    from aitm_usage.effort import session_publication
    from aitm_usage.effort.pinned_report import report_path
    from aitm_usage.effort.session_publication import PublicationHold

    work, git, pin = repo_pair
    (work.root / "withdrawn.md").write_bytes(b"withdrawn planning revision")
    withdrawn = git.commit(work, "superseded planning change")
    git.push(work)
    observed_parents = []
    run = session_publication.subprocess.run

    def rewind_before_push(command, **options):
        if command[3] == "push":
            if not observed_parents:
                git.tip = pin
            candidate = command[-1].split(":", 1)[0]
            observed_parents.append(git.commits[candidate].parent)
        return run(command, **options)

    monkeypatch.setattr(session_publication.subprocess, "run", rewind_before_push)
    data = envelope(pin)
    report_id, artifact = publication.publish_pinned_report(
        work.root, str(git.remote), data
    )
    path = report_path(STORY, report_id)
    assert observed_parents == [withdrawn, pin]
    assert git.tip == artifact
    assert git.changed_paths(artifact) == [path]
    assert git.commits[artifact].parent == pin
    assert git.read(artifact, path) == data
    assert git.commits[artifact].raw.split(b"\n\n", 1)[1] == (
        b"Publish pinned story effort report\n"
    )
    assert work.head == withdrawn and not work.refs

    observed_parents.clear()
    with pytest.raises(
        PublicationHold, match="outside the authorized planning history"
    ):
        publication.publish_pinned_report(
            work.root, str(git.remote), envelope("f" * 40)
        )
    assert not observed_parents
    assert git.tip == artifact and not work.refs


def test_unavailable_planning_tip_holds_and_releases_exact_private_refs(
    repo_pair, monkeypatch
):
    from aitm_usage.effort import pinned_publication as publication
    from aitm_usage.effort.session_publication import (
        GitReceiptPublisher,
        PublicationHold,
    )

    work, git, pin = repo_pair
    remote = str(git.remote)
    existing = "refs/aitm/pinned-report-publication/existing"
    data = envelope(pin)
    fetched = []
    removed = []
    remove_fetched_ref = GitReceiptPublisher.remove_report_fetch_ref

    def no_tip(adapter, requested_remote, ref):
        assert adapter.repository == work.root and requested_remote == remote
        assert (
            ref.startswith("refs/aitm/pinned-report-publication/") and ref != existing
        )
        fetched.append((adapter, ref))
        # A failed attempt can leave its private ref behind.
        work.refs[ref] = pin
        return None

    def release(adapter, ref):
        removed.append((adapter, ref))
        remove_fetched_ref(adapter, ref)

    monkeypatch.setattr(GitReceiptPublisher, "fetch_report_tip", no_tip)
    monkeypatch.setattr(GitReceiptPublisher, "remove_report_fetch_ref", release)
    with monkeypatch.context() as preexisting:
        preexisting.setitem(work.refs, existing, pin)
        with pytest.raises(
            PublicationHold, match="remains unverified after bounded retries"
        ):
            publication.publish_pinned_report(work.root, remote, data)
        (publication_fetch,) = set(fetched)
        assert len(fetched) == publication._MAX_PUSHES + 1
        assert removed == [publication_fetch]

        with pytest.raises(
            PublicationHold, match="Cannot verify planning report registration"
        ):
            publication.prepare_report_registration(
                work.root,
                remote,
                data,
                pin,
                operator_ref="operator-1",
                recorded_at_utc=RECORDED,
            )
        assert len(fetched) == publication._MAX_PUSHES + 2
        registration_fetch = fetched[-1]
        assert registration_fetch[1] != publication_fetch[1]
        assert removed == [publication_fetch, registration_fetch]
        assert work.refs == {existing: pin}
        assert git.tip == pin


def _assert_registration_readback(work, git, pin, data, report_id, artifact):
    from aitm_usage.effort.pinned_publication import prepare_report_registration
    from aitm_usage.effort.session_publication import PublicationHold

    checkout, remote = work.root, git.remote

    def prepare(published_commit=artifact):
        return prepare_report_registration(
            checkout,
            str(remote),
            data,
            published_commit,
            operator_ref="operator-1",
            recorded_at_utc=RECORDED,
        )

    with pytest.raises(PublicationHold, match="readback"):
        prepare(pin)
    event = prepare()
    assert event["data"]["report_id"] == report_id
    assert event["data"]["artifact_commit"] == artifact
    assert event["data"]["scope"] == {"story": STORY, "project": PROJECT}
    assert event["data"]["sha256"] == hashlib.sha256(data).hexdigest()
    git.reset(work, artifact)
    events = checkout / STORY_ROOT / "events.jsonl"
    events.write_bytes(raw(event) + b"\n")
    registered = git.commit(work, "record report pair")
    git.push(work)
    assert prepare() is None
    assert git.tip == registered
    event["data"]["sha256"] = "0" * 64
    events.write_bytes(raw(event) + b"\n")
    conflict = git.commit(work, "conflicting registration")
    git.push(work)
    with pytest.raises(PublicationHold, match="conflicting.*registration"):
        prepare()
    assert git.tip == conflict


def test_registration_replays_exact_fact_and_holds_conflicting_readback():
    from types import SimpleNamespace

    from aitm_usage.effort.pinned_publication import _registration_exists
    from aitm_usage.effort.session_publication import PublicationHold

    report_id = "a" * 64
    data = {
        "kind": "pinned-story-effort-report",
        "report_id": report_id,
        "path": f"attachments/effort/reports/{report_id}.json",
        "cutoff_utc": CUTOFF,
        "scope": {"story": STORY, "project": PROJECT},
        "sha256": "b" * 64,
    }
    event = registration_event(data["path"], b"independent registration", data["kind"])
    event["data"] = data
    body = raw(event) + b"\n"

    def entry(path):
        assert path == f"{STORY_ROOT}/events.jsonl"
        return b"100644", "event-blob"

    def blob(oid):
        assert oid == "event-blob"
        return body

    tree = SimpleNamespace(entry=entry, blob=blob)
    assert _registration_exists(tree, STORY, data)
    conflicting = event | {"data": data | {"sha256": "0" * 64}}
    body = raw(conflicting) + b"\n"
    with pytest.raises(PublicationHold, match="conflicting.*registration"):
        _registration_exists(tree, STORY, data)


def dashboard_view(checkout, pin, selector, git, monkeypatch):
    with monkeypatch.context() as patch:
        if str(REPO_ROOT) not in sys.path:
            patch.syspath_prepend(str(REPO_ROOT))
        from tools.story_dashboard import evidence, usage
        from tools.story_dashboard.snapshot import build_snapshot

        patch.setattr(evidence, "subprocess", SimpleNamespace(run=git.dashboard_run))
        as_of = max(datetime.fromisoformat("2026-11-25T20:00:00Z"), COMMIT_TIME)
        tree = evidence.read_tree(checkout, pin, as_of)
        assert tree.commit_time == COMMIT_TIME
        selector = usage.ReportSelector.from_dict(selector)
        report = usage.select_usage(tree, selector)
        measure = report.stories[STORY].direct
        actual = build_snapshot(tree, selector)["stories"][0]["timing"]["actual"]
        return {
            "cost": str(measure.priced_usd) if measure.priced_usd is not None else None,
            "coverage": measure.coverage,
            "digests": list(report.resolved_receipt_digests),
            "actual_ms": actual["milliseconds"],
        }


def test_complete_cost_projection_is_accepted_by_existing_dashboard(
    repo_pair, monkeypatch
):
    from aitm_usage.effort.pinned_cost import cost_candidate
    from aitm_usage.effort.pinned_publication import publish_pinned_report

    work, git, pin = repo_pair
    checkout, remote = work.root, git.remote
    partial = envelope(pin, complete=False)
    _, partial_artifact = publish_pinned_report(checkout, str(remote), partial)
    selector, _ = selector_and_proof(partial, partial_artifact)
    assert dashboard_view(checkout, partial_artifact, selector, git, monkeypatch) == {
        "cost": None,
        "coverage": "unknown",
        "digests": [],
        "actual_ms": 60_000,
    }

    data = envelope(pin)
    _, artifact = publish_pinned_report(checkout, str(remote), data)
    selector, proof = selector_and_proof(data, artifact)
    outcome = cost_candidate(data, selector, proof)
    assert outcome["status"] == "eligible"
    receipt = raw(outcome["receipt"])
    git.reset(work, artifact)
    target = checkout / STORY_ROOT / outcome["path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(receipt)
    digest = hashlib.sha256(receipt).hexdigest()
    event = registration_event(outcome["path"], receipt, "story-usage-receipt")
    events = checkout / STORY_ROOT / "events.jsonl"
    time_evidence = events.read_bytes()
    events.write_bytes(time_evidence + raw(event) + b"\n")
    latest = git.commit(work, "register the authorized fixture")
    assert dashboard_view(checkout, latest, selector, git, monkeypatch) == {
        "cost": "0.0095",
        "coverage": "complete",
        "digests": [digest],
        "actual_ms": 60_000,
    }
    event["actor"]["on-behalf-of"] = "other-operator"
    events.write_bytes(time_evidence + raw(event) + b"\n")
    other = git.commit(work, "alter operator binding")
    post = dashboard_view(checkout, other, selector, git, monkeypatch)
    assert post["cost"] is None
    assert post["actual_ms"] == 60_000


def test_partial_cost_hold_leaves_existing_dashboard_cost_unknown():
    from aitm_usage.effort.pinned_cost import cost_candidate

    data = envelope("1" * 40, complete=False)
    selector, proof = selector_and_proof(data, "a" * 40)
    assert cost_candidate(data, selector, proof) == {
        "status": "held",
        "reasons": ["coverage-open"],
    }


@pytest.mark.parametrize(
    "field", ["source_sha256", "project_uuid", "verified_story", "selector"]
)
def test_cost_projection_requires_exact_operator_binding(field):
    from aitm_usage.effort.pinned_cost import cost_candidate

    data = envelope("1" * 40)
    selector, proof = selector_and_proof(data, "a" * 40)
    proof[field] = "different"
    assert cost_candidate(data, selector, proof)["status"] == "held"


def test_cost_projection_does_not_trust_eligibility_without_reconciled_coverage():
    from aitm_usage.effort.pinned_cost import cost_candidate

    data = envelope("1" * 40, coverage_override={"expected_turns": 2, "pending": 1})
    selector, proof = selector_and_proof(data, "a" * 40)
    result = cost_candidate(data, selector, proof)
    assert result == {"status": "held", "reasons": ["invalid-complete-cost"]}
