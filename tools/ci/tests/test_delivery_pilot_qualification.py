from datetime import UTC, datetime
from hashlib import sha256
from json import loads
from sys import executable
from types import SimpleNamespace
from uuid import UUID

import pytest
from aitm_usage.effort.delivery_capture import (
    CaptureFault,
    DeliveryRecorder,
    DeliveryScope,
    dispatch_gate,
    run_work,
)

SCOPE = DeliveryScope(UUID(int=1), 1148, UUID(int=2))


def native(event, sequence, **fields):
    return SimpleNamespace(
        event=event,
        sequence=sequence,
        timestamp=datetime.fromtimestamp(
            fields.pop("seconds", sequence), UTC
        ).isoformat(),
        operation=fields.pop("operation", f"{event}-operation"),
        event_type=fields.pop("event_type", "core.state.changed"),
        phase=fields.pop("phase", None),
        attempt=fields.pop("attempt", "attempt"),
        binding=fields.pop("binding", None),
        generation=fields.pop("generation", None),
        **fields,
    )


def test_admits_supervised_preparation_before_pickup(tmp_path):
    from delivery_actual_source import _verified_start
    from tools.story_dashboard.delivery import Work

    clock = iter((2000, 3000, 11000, 12000, 14000, 20000, 31000))
    recorder = DeliveryRecorder(tmp_path / "preparation.db", clock=lambda: next(clock))
    recorder.append(SCOPE, "enrollment", "owner", "enroll", children=[])
    recorder.append(SCOPE, "park", "owner", "phase", phase="ready", source="ready")
    recorder.append(
        SCOPE, "prepare", "owner", "phase", phase="preparation", source="plan"
    )
    result = run_work(
        recorder,
        SCOPE,
        "design-read",
        "owner",
        "tool",
        "planning-read",
        [executable, "-c", "pass"],
    )
    assert result.exit_code == 0
    recorder.append(SCOPE, "pickup", "owner", "phase", phase="active", source="dev")
    recorder.append(SCOPE, "done", "owner", "done", source="done", children=[])
    rows = loads(recorder.bundle(SCOPE))["events"]
    ready = native("ready", 3, state="ready-for-plan")
    plan = native("plan", 10, state="plan")
    pickup = native("dev", 20, state="dev")
    start, end = (row["utc_ms"] for row in rows if row["kind"].startswith("work-"))
    work = (Work("design-read", "tool", (start, end)),)

    assert (
        _verified_start(rows, [ready, plan, pickup], pickup, work, owner_since=4000)
        == 12000
    )
    with pytest.raises(CaptureFault, match="current non-parking"):
        _verified_start(rows, [ready, pickup], pickup, work, owner_since=4000)
    with pytest.raises(CaptureFault, match="preparation scope"):
        _verified_start(
            rows,
            [ready, plan, pickup],
            pickup,
            (Work("design-read", "tool", (9000, end)),),
            owner_since=4000,
        )


def test_reopened_receipt_publishes_cumulative_actual(monkeypatch):
    import delivery_actual_source as source
    from tools.story_dashboard.delivery import CloseKey, VerifiedCycle

    files = {}
    preimage = SimpleNamespace(tree="before-tree", revision="before")
    published = SimpleNamespace(tree="published-tree", revision="published")
    repo = SimpleNamespace(
        root="local",
        read_tree=lambda revision: preimage if revision == "before" else published,
        read_blobs=lambda tree, paths: {path: files.get(path) for path in paths},
        has_regular_blob=lambda tree, path: path in files,
        record_origin=lambda tree, path: published,
        parent=lambda commit: preimage.revision,
        is_ancestor=lambda left, right: (left, right) == ("signed-close", "before"),
    )
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(planning_remote="private")
    )
    monkeypatch.setattr(
        source,
        "preflight_policy",
        lambda current: SimpleNamespace(
            views=SimpleNamespace(
                shared=SimpleNamespace(
                    status="verified", valid_tip="published" if files else "before"
                )
            )
        ),
    )
    terminal = SimpleNamespace(
        close_receipt_digest="signed", delivery_proof_digest="proof", event="done"
    )
    basis = SimpleNamespace(
        installation=installation,
        origin="signed-close",
        source_blobs={},
        store="store",
        receipt=SimpleNamespace(digest="provider"),
        inventory=SimpleNamespace(terminal=terminal, journal_sha256="journal"),
    )
    path = source._artifact_path(SCOPE)
    receipt_path = path.removesuffix(".json") + "-qualification.json"

    def publish(scope, code, remote, *, bundle, qualification, **kwargs):
        files.update({path: bundle, receipt_path: qualification})

    monkeypatch.setattr(source, "publish_delivery_qualification", publish)
    project = str(SCOPE.project)
    previous = VerifiedCycle(CloseKey(project, SCOPE.story, "first"), "1", 10, 70)
    latest = VerifiedCycle(CloseKey(project, SCOPE.story, "second"), "2", 100, 115)
    arguments = basis, SCOPE, (previous, latest), b"bundle", {"count": 3}

    assert source._verify_publication(*arguments, publish=True) == "published"
    initial = files[receipt_path]
    assert loads(initial)["delivery"]["actual_ms"] == 75
    assert loads(initial)["delivery"]["closes"] == ["first", "second"]
    assert source._verify_publication(*arguments, publish=False) == "published"
    assert files[receipt_path] == initial


@pytest.fixture
def sealed(tmp_path):
    def make(
        *,
        pickup_source="pickup",
        successor="first:2",
        gate=True,
        alternate=False,
        overlap=False,
        reviewer_candidate="reviewed-candidate",
        supervised_reviewer=True,
    ):
        clock = iter(
            (
                1500,
                3000,
                5000,
                5100,
                5200,
                6000,
                6100,
                7100,
                7200,
                7300,
                *((7350, 7450) if reviewer_candidate else ()),
                *((7500, 7600) if overlap else ()),
                7900,
                *((8100, 8200) if overlap else ()),
                10000,
                12000,
            )
        )
        database = tmp_path / ("mirrored.sqlite" if alternate else "delivery.sqlite")
        recorder = DeliveryRecorder(database, clock=lambda: next(clock))

        def append(identity, kind, assignment="first:1", **facts):
            recorder.append(SCOPE, identity, assignment, kind, **facts)

        append("dispatch", "enroll", children=[])
        append(
            "mirrored-ready" if alternate else "ready-mark",
            "phase",
            phase="ready",
            source="ready",
        )
        append("active-mark", "phase", phase="active", source=pickup_source)
        run_work(
            recorder,
            SCOPE,
            "tool",
            "first:1",
            "tool",
            "selected-tool",
            [executable, "-c", "pass"],
        )
        if gate:
            dispatch_gate(
                recorder,
                SCOPE,
                "pause",
                "first:1",
                "block",
                lambda: True,
                request="user",
                source="user-gate",
            )
        append("move", "transfer", successor=successor)
        if gate:
            dispatch_gate(
                DeliveryRecorder(database, clock=lambda: next(clock)),
                SCOPE,
                "resume",
                successor,
                "decision",
                lambda: True,
                request="user",
                disposition="reply",
                source="user-answer",
            )
        else:
            for _ in range(4):
                next(clock)
        if reviewer_candidate and supervised_reviewer:
            run_work(
                recorder,
                SCOPE,
                "native-review",
                successor,
                "review",
                reviewer_candidate,
                [executable, "-c", "pass"],
            )
        elif reviewer_candidate:
            append(
                "manual-reviewer-start",
                "work-start",
                successor,
                operation="native-review",
                role="review",
                source=reviewer_candidate,
            )
            append(
                "manual-reviewer-end",
                "work-end",
                successor,
                operation="native-review",
                outcome="exited",
                exit_code=0,
            )
        if overlap:
            dispatch_gate(
                recorder,
                SCOPE,
                "second-pause",
                successor,
                "block",
                lambda: True,
                request="second-user",
                source="second-user-gate",
            )
        append(
            "hosted-start",
            "work-start",
            successor,
            operation="dispatch",
            role="ci",
            source="dispatch",
        )
        if overlap:
            dispatch_gate(
                recorder,
                SCOPE,
                "second-resume",
                successor,
                "decision",
                lambda: True,
                request="second-user",
                disposition="reply",
                source="second-user-answer",
            )
        append(
            "hosted-end",
            "work-end",
            successor,
            operation="dispatch",
            outcome="exited",
            exit_code=0,
        )
        append("closed", "done", successor, source="done", children=[])
        return recorder.bundle(SCOPE), DeliveryRecorder(database)

    return make


def source():
    backlog = native("backlog", 1, phase="backlog")
    backlog_exit = native("design", 2)
    ready = native("ready", 3, phase="ready")
    departure = native("plan", 4)
    pickup = native("pickup", 7, phase="pickup", seconds=5, operation="pickup-op")
    started = native(
        "started",
        6,
        event_type="core.attempt.started",
        seconds=5,
        operation="pickup-op",
        binding="first",
        generation=1,
    )
    first = native(
        "holder-first",
        5,
        session="old-session",
        seconds=4,
        event_type="core.session.started",
        purpose="implementation",
        binding="first",
        generation=1,
    )
    retired = native(
        "retired",
        8,
        event_type="core.session.ended",
        seconds=7,
        binding="first",
        generation=1,
        operation="rebound-op",
        session="old-session",
    )
    rebound = native(
        "rebound",
        10,
        operation="rebound-op",
        seconds=7,
        event_type="core.attempt.implementation-rebound",
        binding="first",
        generation=2,
        prior_binding="first",
        prior_generation=1,
    )
    successor = native(
        "holder-next",
        9,
        operation="rebound-op",
        session="new-session",
        seconds=7,
        event_type="core.session.started",
        purpose="implementation",
        binding="first",
        generation=2,
    )
    done = native("done", 11, phase="done")
    scope = SimpleNamespace(
        **SCOPE.wire(),
        store="store",
        attempt="attempt",
        generation=2,
        assignment="first",
        operation="dispatch",
        policy="policy",
        core_workflow="workflow",
        commit="reviewed-candidate",
    )
    return SimpleNamespace(
        review_id="native-review",
        inventory=SimpleNamespace(
            story=SCOPE.story,
            cycle_first_sequence=1,
            missing=(),
            policy="policy",
            boundaries=(
                backlog,
                backlog_exit,
                ready,
                departure,
                first,
                started,
                pickup,
                retired,
                successor,
                rebound,
                done,
            ),
            parking_intervals=(
                SimpleNamespace(phase="backlog", entry=backlog, exit=backlog_exit),
                SimpleNamespace(phase="ready", entry=ready, exit=departure),
            ),
            terminal=SimpleNamespace(
                event="done",
                close_receipt_digest="close-digest",
                delivery_proof_digest="proof-digest",
            ),
        ),
        close=SimpleNamespace(
            story=SCOPE.story,
            attempt="attempt",
            generation=2,
            policy="policy",
            delivery_digest="proof-digest",
        ),
        store="store",
        workflow="workflow",
        enrollment=SimpleNamespace(operation="dispatch"),
        receipt=SimpleNamespace(
            digest="hosted-digest",
            sent=SimpleNamespace(
                claim=SimpleNamespace(scope=scope), sent_at="1970-01-01T00:00:08+00:00"
            ),
            evidence=SimpleNamespace(
                run_id=1234,
                run_attempt=1,
                job=SimpleNamespace(
                    started_at="1970-01-01T00:00:08+00:00",
                    completed_at="1970-01-01T00:00:09+00:00",
                ),
            ),
        ),
    )


def test_reconciles_exact_native_and_managed_coverage(sealed):
    from delivery_pilot_qualification import reconcile_capture

    bundle, producer = sealed()
    coverage = reconcile_capture(source(), SCOPE, bundle, producer.checkpoint(SCOPE))
    reviewer = coverage["managed_reviewer_interval"]
    assert (reviewer["native_review"], reviewer["candidate"]) == (
        "native-review",
        "reviewed-candidate",
    )
    assert (reviewer["start_utc_ms"], reviewer["end_utc_ms"]) == (7350, 7450)
    assert coverage["bundle_sha256"] == sha256(bundle).hexdigest()
    assert coverage["checkpoint"]["count"] == 15
    assert coverage["parking"] == [
        {"phase": "backlog", "entry": "backlog", "exit": "design"},
        {"phase": "ready", "entry": "ready", "exit": "plan"},
    ]
    assert coverage["assignment_events"] == [
        "holder-first",
        "retired",
        "holder-next",
        "rebound",
    ]
    assert coverage["managed_transfer_events"] == ["move"]
    assert coverage["managed_hosted_events"] == ["hosted-start", "hosted-end"]
    assert coverage["done"] == "done"


@pytest.mark.parametrize(
    "gap",
    [
        "pickup",
        "handoff",
        "pause",
        "checkpoint",
        "enrolled-cycle",
        "source-gap",
        "run-timing",
    ],
)
def test_holds_incomplete_or_disagreeing_coverage(sealed, gap):
    from delivery_pilot_qualification import reconcile_capture

    basis = source()
    bundle, producer = sealed(
        pickup_source="foreign-pickup" if gap == "pickup" else "pickup",
        successor="foreign-holder:2" if gap == "handoff" else "first:2",
        gate=gap != "pause",
    )
    mark = producer.checkpoint(SCOPE)
    if gap == "checkpoint":
        mark = {**mark, "digest": "f" * 64}
    if gap == "enrolled-cycle":
        basis.receipt.sent.claim.scope.cycle = str(UUID(int=3))
    if gap == "source-gap":
        basis.inventory.missing = ("ready",)
    if gap == "run-timing":
        basis.receipt.evidence.job.completed_at = "1970-01-01T00:00:13+00:00"
    with pytest.raises((CaptureFault, ValueError)):
        reconcile_capture(basis, SCOPE, bundle, mark)


def test_publication_replay_adopts_same_bytes_after_lost_ack(tmp_path, monkeypatch):
    from aitm_usage.effort import delivery_publication as publication

    head, terminal, applied = "a" * 40, "b" * 40, "c" * 40
    source_path = ".aitm/stories/011/1148/events.jsonl"
    story_path = ".aitm/stories/011/1148/story.md"
    views = {
        head: {
            story_path: b'---\n{"id":1148,"schema":"aitm.story/v1"}\n---\n',
            source_path: b"closed",
        },
    }

    class Transport:
        live = head
        pushes = 0

        def native_planning_endpoint(self, remote):
            assert remote == "selected"
            return "pinned-endpoint"

        def fetch_native_planning_tip(self, remote, endpoint, fetch_ref):
            assert (remote, endpoint) == ("selected", "pinned-endpoint")
            return self.live

        def remove_report_fetch_ref(self, fetch_ref):
            pass

        def is_ancestor(self, commit, tip):
            return commit == terminal or commit == head and tip in (head, applied)

        def has_exact_parent(self, commit, parent):
            return (commit, parent) == (applied, head)

        def tree_entry(self, tip, path):
            data = views[tip].get(path)
            return (b"100644", data) if data else None

        def blob(self, data):
            return data

        def blob_matches(self, blob, expected, *, max_bytes):
            return blob == expected

        def recent_path_commits(self, tip, path):
            return [applied] if path not in views[head] and path in views[tip] else []

        def stage_delivery(self, index, tip, files):
            assert tip == head
            assert len(files) == 2
            return files

        def push_native_planning(self, remote, endpoint, candidate):
            assert (remote, endpoint) == ("selected", "pinned-endpoint")
            self.pushes += 1
            views[applied] = views[head] | candidate
            self.live = applied
            # Delivery succeeded, but the acknowledgment never arrives.
            raise TimeoutError

    transport = Transport()
    monkeypatch.setattr(publication, "GitReceiptPublisher", lambda repo: transport)
    params = dict(
        scope=SCOPE,
        repository=tmp_path,
        authorized_remote="selected",
        expected_head=head,
        terminal_commit=terminal,
        source_blobs={source_path: b"closed"},
        bundle=b"exact bundle",
        qualification=b"exact qualified receipt",
    )
    path, revision = publication.publish_delivery_qualification(**params)
    assert path.endswith("-qualification.json")
    assert revision == applied
    assert views[applied][path] == b"exact qualified receipt"
    assert b"exact bundle" in views[applied].values()
    assert publication.publish_delivery_qualification(**params) == (path, revision)
    assert transport.pushes == 1

    with pytest.raises(publication.PublicationHold, match="conflicting immutable"):
        publication.publish_delivery_qualification(
            **(params | {"qualification": b"changed"})
        )
    assert transport.pushes == 1


@pytest.mark.parametrize("provider_matches", [True, False])
def test_qualification_rechecks_provider_before_any_publication(
    sealed, monkeypatch, tmp_path, provider_matches
):
    import json

    import delivery_pilot_qualification as qualify

    basis = source()
    basis.installation = SimpleNamespace(
        repository=SimpleNamespace(root=tmp_path),
        store=SimpleNamespace(
            planning_ref="refs/heads/planning", planning_remote="approved-origin"
        ),
    )
    basis.origin = "b" * 40
    basis.source_blobs = {"evidence": b"expected"}
    basis.inventory.journal_sha256 = "c" * 64
    basis.receipt.sent.send_id = "original-sender"
    basis.receipt.evidence.invocation = "authenticated-invocation"
    bundle, producer = sealed()
    calls = []

    class Ledger:
        def producer_database(self, operation):
            assert operation == "dispatch"
            return producer.database

        def recover(self, claim):
            assert claim == basis.receipt.sent.claim
            return "private-value"

        def acknowledged(self, claim, sender):
            assert claim == basis.receipt.sent.claim
            assert sender == "original-sender"
            return None

    def observe(scope, nonce, sent_at, acknowledged_run_id):
        assert scope == basis.receipt.sent.claim.scope
        assert nonce == "private-value"
        assert sent_at == "1970-01-01T00:00:08+00:00"
        assert acknowledged_run_id is None
        return basis.receipt.evidence if provider_matches else None

    def publish(scope, repository, remote, **kwargs):
        assert (scope, repository, remote) == (SCOPE, tmp_path, "approved-origin")
        assert kwargs["source_blobs"] == {"evidence": b"expected"}
        assert kwargs["bundle"] == bundle
        assert kwargs["expected_head"] == "a" * 40
        assert kwargs["terminal_commit"] == "b" * 40
        envelope = kwargs["qualification"]
        assert b"private-value" not in envelope
        assert json.loads(envelope)["provider"]["run"] == 1234
        calls.append(json.loads(envelope))
        return "qualification.json", "d" * 40

    monkeypatch.setattr(qualify, "publish_delivery_qualification", publish)
    if provider_matches:
        assert qualify.publish_qualified_pilot(
            basis, SCOPE, bundle, Ledger(), observe, "a" * 40
        ) == ("qualification.json", "d" * 40)
        assert len(calls) == 1
    else:
        with pytest.raises(ValueError, match="provider readback"):
            qualify.publish_qualified_pilot(
                basis, SCOPE, bundle, Ledger(), observe, "a" * 40
            )
        assert calls == []


def test_alternate_producer_seal_cannot_qualify_registered_cycle(sealed):
    import delivery_pilot_qualification as qualify

    _, registered = sealed()
    alternate_bundle, alternate = sealed(alternate=True)
    basis = source()
    assert qualify.reconcile_capture(
        basis, SCOPE, alternate_bundle, alternate.checkpoint(SCOPE)
    )

    class RegisteredLedger:
        def producer_database(self, operation):
            assert operation == basis.enrollment.operation
            return registered.database

    def observe(*_):
        pytest.fail("Provider observation started for the alternate producer bundle")

    with pytest.raises(CaptureFault, match="expected checkpoint"):
        qualify.publish_qualified_pilot(
            basis, SCOPE, alternate_bundle, RegisteredLedger(), observe, "a" * 40
        )


def test_rejects_a_second_user_pause_overlapping_hosted_observation(sealed):
    from delivery_pilot_qualification import reconcile_capture

    bundle, producer = sealed(overlap=True)
    with pytest.raises(CaptureFault, match="pause must finish"):
        reconcile_capture(source(), SCOPE, bundle, producer.checkpoint(SCOPE))


@pytest.mark.parametrize("route", ["verified", "different-push-url"])
def test_native_qualification_publishes_to_named_planning_remote(tmp_path, route):
    from subprocess import run

    from aitm_usage.effort.delivery_publication import publish_delivery_qualification
    from aitm_usage.effort.session_publication import PublicationHold

    checkout = tmp_path / "checkout"
    remote = tmp_path / "shared planning.git"
    unrelated = tmp_path / "other.git"
    checkout.mkdir()

    def git(*args, repo=checkout, check=True):
        return run(
            ["git", "-C", str(repo), *map(str, args)], check=check, capture_output=True
        ).stdout

    git("init", "-q")
    git("init", "-q", "--bare", remote)
    git("init", "-q", "--bare", unrelated)
    git("config", "user.name", "Pilot fixture")
    git("config", "user.email", "pilot@example.invalid")
    git("remote", "add", "origin", unrelated)
    git("remote", "add", "pilot-planning", remote)
    story = checkout / ".aitm/stories/000/1"
    story.mkdir(parents=True)
    (story / "story.md").write_bytes(
        b'---\n{\n  "id": 1,\n  "schema": "aitm.story/v1"\n}\n---\n\n# Pilot\n'
    )
    (story / "events.jsonl").write_bytes(b"fixture journal\n")
    git("add", ".aitm")
    git("commit", "-qm", "native fixture")
    expected = git("rev-parse", "HEAD").decode().strip()
    git("push", "-q", "pilot-planning", "HEAD:refs/heads/planning")
    git("push", "-q", "origin", "HEAD:refs/heads/planning")
    if route == "different-push-url":
        git("remote", "set-url", "--push", "pilot-planning", unrelated)
    hook = checkout / ".git/hooks/pre-push"
    hook.write_text("#!/bin/sh\necho called >> .git/pilot-pre-push-witness\n")
    hook.chmod(0o700)
    scope = DeliveryScope(SCOPE.project, 1, SCOPE.cycle)
    kwargs = dict(
        expected_head=expected,
        terminal_commit=expected,
        source_blobs={".aitm/stories/000/1/events.jsonl": b"fixture journal\n"},
        bundle=b"fixture bundle",
        qualification=b"fixture qualification",
    )

    def publish():
        return publish_delivery_qualification(
            scope, checkout, "pilot-planning", **kwargs
        )

    if route == "different-push-url":
        with pytest.raises(PublicationHold, match="fetch and push endpoint"):
            publish()
        assert (
            git("rev-parse", "refs/heads/planning", repo=remote).decode().strip()
            == expected
        )
        assert not (checkout / ".git/pilot-pre-push-witness").exists()
    else:
        path, applied = publish()
        assert publish() == (path, applied)
        assert (
            git("rev-parse", "refs/heads/planning", repo=remote).decode().strip()
            == applied
        )
        assert git("rev-parse", f"{applied}^", repo=remote).decode().strip() == expected
        assert git("show", f"{applied}:{path}", repo=remote) == b"fixture qualification"
        bundle_path = path.replace("-qualification.json", ".json")
        assert git("show", f"{applied}:{bundle_path}", repo=remote) == b"fixture bundle"
        assert git("rev-parse", "HEAD").decode().strip() == expected
        assert (checkout / ".git/pilot-pre-push-witness").read_bytes() == b"called\n"
    assert (
        git("rev-parse", "refs/heads/planning", repo=unrelated).decode().strip()
        == expected
    )


@pytest.mark.parametrize("reviewer_candidate", [None, "another-candidate"])
def test_requires_timing_for_the_exact_native_reviewer(sealed, reviewer_candidate):
    from delivery_pilot_qualification import reconcile_capture

    bundle, producer = sealed(reviewer_candidate=reviewer_candidate)
    with pytest.raises(CaptureFault, match="[Rr]eviewer"):
        reconcile_capture(source(), SCOPE, bundle, producer.checkpoint(SCOPE))


def test_manually_asserted_reviewer_times_cannot_qualify(sealed):
    from delivery_pilot_qualification import reconcile_capture

    bundle, producer = sealed(supervised_reviewer=False)
    with pytest.raises(CaptureFault, match="Managed reviewer interval"):
        reconcile_capture(source(), SCOPE, bundle, producer.checkpoint(SCOPE))
