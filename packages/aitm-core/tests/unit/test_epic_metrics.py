from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import story_event_path
from aitm_core.signoff import CloseReceipt
from aitm_core.store.backend import Snapshot
from tests.unit.test_c28_transitions import context as context


def pinned_usage(
    story,
    root,
    *,
    receipt_timing=(),
    identity="b" * 64,
    price="0.0012",
    revision=1,
    tokens=None,
    engagement=None,
):
    def canonical(value):
        return (dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()

    def digest(content):
        return sha256(content).hexdigest()

    text = "Pinned usage fixture\n"
    provenance = {
        "project": "99999999-1111-2222-3333-444444444444",
        "story": story,
        "rate_sha256": "c" * 64,
        "planning_commit": "d" * 40,
        "window": {"cutoff_utc": "2026-12-07T00:00:00Z"},
        "inputs": {
            "receipts": [{"identity": identity, "revision": revision}],
            "timing": list(receipt_timing),
        },
    }
    report = {
        "api_price_basis": "standard-api-equivalent",
        "engagement_us": engagement,
        "engagement_coverage": {
            "status": "complete" if engagement is not None else "unknown"
        },
        "turns": [
            {
                "identity": identity,
                "revision": revision,
                "provider": "codex",
                "model": "model-1",
                "coverage": "complete",
                "outcome": "completed",
                "exclusion": None,
                "usage_scope": "bounded",
                "tokens": tokens
                if tokens is not None
                else {"cached_input": 100, "new_input": 300, "output": 50},
                "api_estimate_usd": price,
            }
        ],
    }
    body = {
        "schema": "aitm.story-effort-report/v1",
        "renderer": "story-effort-text/v1",
        "manifest": provenance,
        "report": report,
        "text": text,
        "digests": {
            "manifest": digest(canonical(provenance)),
            "report": digest(canonical(report)),
            "text": digest(text.encode()),
        },
    }
    report_id = digest(canonical(body))
    return f"{root}/attachments/effort/reports/{report_id}.json", canonical(
        body | {"report_id": report_id}
    )


def test_epic_report_rolls_up_direct_descendant_records_and_prices_turns(monkeypatch):
    from aitm_core import epic_metrics

    epic_path = ".aitm/stories/000/10"
    nested_path = ".aitm/stories/000/11"
    leaf_path = ".aitm/stories/000/12"
    usage_path, usage = pinned_usage(12, leaf_path)
    blobs = {
        story_event_path(11): b"nested journal",
        story_event_path(12): b"leaf journal",
        f"{nested_path}/retro/Epic-aggregate-metrics.md": b"DO NOT SUM NESTED REPORT",
        f"{nested_path}/retro/2026-11-01-11-agent-cost.md": b"| Codex | 800 | 40 | 10 | Partial | Unknown |\n",
        f"{nested_path}/retro/2026-11-02-11-agent-cost.md": b"| Codex | 900 | 80 | 11 | Partial | Unknown |\n",
        usage_path: usage,
        f"{epic_path}/retro/2026-11-01-10-agent-cost.md": b"| Grok | 6 | 7 | 8 | One call | Unknown |\n",
    }
    children = {
        b"nested journal": SimpleNamespace(
            story_id=11,
            kind="epic",
            relationships=Relationships(parent=10, children=(12,)),
        ),
        b"leaf journal": SimpleNamespace(
            story_id=12, kind="story", relationships=Relationships(parent=11)
        ),
    }
    monkeypatch.setattr(
        epic_metrics,
        "fold",
        lambda lines, _: SimpleNamespace(
            story_id=children[b"".join(lines)].story_id,
            domains={"lifecycle": children[b"".join(lines)]},
        ),
    )
    repo = Mock()
    repo.is_ancestor.return_value = True
    repo.scoped_tree_path_names.side_effect = lambda tree, base: tuple(
        p for p in blobs if p.startswith(base + "/")
    )
    repo.read_blobs.side_effect = lambda tree, paths: {p: blobs.get(p) for p in paths}
    view = SimpleNamespace(
        story=10,
        repo=repo,
        snapshot=Snapshot("store", "a" * 40, "b" * 40),
        raw=b"",
        state=None,
        life=SimpleNamespace(relationships=Relationships(children=(11,))),
    )
    stamp = datetime(2026, 12, 8, tzinfo=UTC)
    outcome = SimpleNamespace(actual_agent_hours=0.25, qualification="partial")
    report, reads = epic_metrics.build_report(view, outcome, stamp)
    contents = report.decode()
    assert "#11" in contents and "#12" in contents
    assert "DO NOT SUM" not in contents
    assert "900 | 80 | 11" in contents and "800 | 40 | 10" not in contents
    assert "codex | model-1" in contents and "$0.0012" in contents
    assert "1,006 | 387 | 69" in contents
    assert "15m 0s | Partial" in contents
    assert "Billed cost" in contents and "Unknown" in contents
    assert {read.path for read in reads} >= {
        usage_path,
        story_event_path(12),
    }


def test_close_receipt_can_pin_epic_report_without_changing_old_wire_shape():
    assert "epic_metrics_digest" in CloseReceipt.model_fields
    field = CloseReceipt.model_fields["epic_metrics_digest"]
    assert field.default is None and field.exclude_if(None)


@pytest.mark.parametrize("enabled", [True, False, "batch"])
def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
    context, monkeypatch, enabled
):
    from contextlib import nullcontext
    from dataclasses import replace

    from aitm_core import signoff
    from aitm_core.housekeeping import routes
    from aitm_core.housekeeping.model import Observation, Target
    from aitm_core.housekeeping.operations import Journal
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.common import LocalOutcome
    from aitm_core.models.lifecycle import SigningAgent
    from aitm_core.reviews import activation
    from aitm_core.reviews.source_record import SourceReviewRefusal
    from aitm_core.services import ServicePorts
    from tests.unit.test_c71_split import seeded, with_history
    from tests.unit.test_housekeeping_routes import Board, traversal
    from tests.unit.test_housekeeping_rules import BASE, IDS, OBS, S

    request = seeded(context, initial="review", kind="epic")
    root = story_event_path(request.story).removesuffix("/events.jsonl")
    metrics = f"{root}/retro/Epic-aggregate-metrics.md"
    prior_metrics = b"# Prior metrics\n"
    raw = request.backend.read(
        request.backend.snapshot(), (story_event_path(request.story),)
    )[story_event_path(request.story)]
    request = with_history(request, raw, **{metrics: prior_metrics})
    batch = SimpleNamespace(fields=(), apply=Mock(), audit={}, published=Mock())
    if enabled:
        wf = request.profile
        states = tuple(
            s.model_copy(
                update={
                    "on_enter": (*s.on_enter, *IDS),
                    "action": (signoff.PROJECTION.id,)
                    if enabled == "batch"
                    else s.action,
                }
            )
            if s.id == wf.lifecycle.terminal
            else s
            for s in wf.states
        )
        request = replace(request, profile=wf.model_copy(update={"states": states}))

        def route(view, profile, edge, identity, *args):
            b = Board()
            b.values = {
                Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()
            }
            s = replace(
                S, kind="epic", policy=request.policy_digest, workflow=wf.source.digest
            )
            j = Journal(request.backend, view.snapshot, request.owner)
            t = traversal(IDS, b, j, s, base=BASE)
            t.intent = replace(t.intent, operation=identity)
            if enabled == "batch":
                t.batch = batch
                for key in ("issue-closed", "board-terminal"):
                    b.values[Target(S.repo, 1, key)] = Observation(True, "2")
            return t

        monkeypatch.setattr(routes, "close_route", route)
    repo = Mock()
    repo.scoped_tree_path_names.return_value = ()
    repo.read_blobs.side_effect = lambda tree, paths: request.backend.read(
        request.backend.snapshot(), paths
    )
    guard = Mock(return_value=GuardDecision("pass", "aggregate-required-scope-current"))
    monkeypatch.setattr(signoff, "evaluate_kind_guard", guard, raising=False)
    monkeypatch.setattr(signoff, "load_profile", lambda policy: request.profile)
    registry = request.registry
    if enabled == "batch":
        registry = Mock()
        registry.resolve.return_value.registration = signoff.PROJECTION
    monkeypatch.setattr(signoff, "load_extensions", lambda *a, **kw: registry)
    captured = []

    def commit(installation, op, expected, ports):
        result = request.backend.transact(op, expected)
        captured.append((op, expected, result))
        repo.record_origin.return_value = result.snapshot
        repo.parent.return_value = expected.revision
        repo.read_tree.side_effect = lambda revision: (
            expected if revision == expected.revision else result.snapshot
        )
        return result

    monkeypatch.setattr(signoff, "mutate", commit)
    binding = SimpleNamespace(
        identity="plan-1",
        generation=1,
        session="planner",
        purpose=BindingPurpose.PLANNING,
        attempt=None,
    )
    authority = SimpleNamespace(
        story=request.story,
        session=binding.session,
        owner=request.owner,
        workspace=SimpleNamespace(
            installation=SimpleNamespace(store=SimpleNamespace(planning_remote=None)),
            lock=nullcontext,
            repo=repo,
        ),
        ports=ServicePorts(),
        require=lambda: binding,
    )
    policy = SimpleNamespace(
        source=SimpleNamespace(digest=request.policy_digest),
        config=SimpleNamespace(enforcement=SimpleNamespace(mode=request.mode)),
    )
    path = story_event_path(request.story)

    def current_policy(*args, **kwargs):
        snapshot = request.backend.snapshot()
        return SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=policy,
            views=SimpleNamespace(
                planning=SimpleNamespace(observed_commit=snapshot.revision)
            ),
        )

    monkeypatch.setattr(activation, "preflight_policy", current_policy)
    monkeypatch.setattr(
        activation,
        "backend",
        lambda *args: SimpleNamespace(
            read_tree=lambda revision: request.backend.snapshot()
        ),
    )

    def current():
        return activation._load(authority, allow_epic=True, allow_closed=True)

    with pytest.raises(SourceReviewRefusal, match="implementation binding"):
        activation._load(authority)
    binding.attempt = "illegal-attempt"
    with pytest.raises(SourceReviewRefusal, match="planning binding"):
        current()
    binding.attempt = None
    retro = signoff.RetroInput(
        story=request.story,
        path=path.replace("events.jsonl", "retro/signoff.md"),
        content=b"# Closeout\n",
        confidence=4,
        by=SigningAgent(kind="agent", session=binding.session),
    )
    with pytest.raises(signoff.SignoffRefused, match="verified aggregate delivery"):
        signoff.signoff(
            authority, retro.model_copy(update={"advisory_unverified": True})
        )
    before = request.backend.snapshot()
    guard.return_value = GuardDecision(
        "blocked", "aggregate-required-child-undelivered"
    )
    with pytest.raises(signoff.SignoffRefused, match="undelivered"):
        signoff.signoff(authority, retro)
    assert request.backend.snapshot() == before
    guard.return_value = GuardDecision("unavailable", "child-evidence-unavailable")
    with pytest.raises(activation.ReviewUnavailable, match="child-evidence"):
        signoff.signoff(authority, retro)
    guard.return_value = GuardDecision("pass", "aggregate-required-scope-current")
    guard.reset_mock()
    result = signoff.signoff(authority, retro)
    assert result.command.local == LocalOutcome.COMPLETED, result.reason
    archived = (
        f"{root}/retro/epic-metrics-history/{sha256(prior_metrics).hexdigest()}.md"
    )
    stored = request.backend.read(result.snapshot, (metrics, retro.path, archived))
    assert stored[archived] == prior_metrics
    assert stored[metrics].startswith(b"# Epic #")
    assert stored[retro.path] == retro.content
    assert current().life.workflow_state.terminal
    assert "attempt" not in current().state.domains
    replayed = signoff.signoff(authority, retro)
    assert replayed.command.local == LocalOutcome.COMPLETED
    assert replayed.snapshot == result.snapshot
    assert guard.call_count == 1

    if enabled == "batch":
        assert not captured[0][0].pending_actions
        batch.apply.assert_called_once_with({})
        batch.published.assert_not_called()  # Local commit without remote verification.
    assert len(captured) == 1
    _verify_native_aggregate(
        monkeypatch, request, repo, authority, captured[0], enabled
    )
    underlying = repo.read_blobs.side_effect

    def tampered(tree, paths):
        result = underlying(tree, paths)
        if metrics in result:
            result[metrics] = b"changed"
        return result

    repo.read_blobs.side_effect = tampered
    with pytest.raises(signoff.SignoffRefused, match="missing or changed"):
        signoff.signoff(authority, retro)


def test_closeout_qualifies_the_installed_aggregate_and_pins_child_proof():
    from aitm_core.services import ServicePorts
    from aitm_core.signoff import _aggregate_close
    from tests.unit.test_c62 import candidate

    call, proof_path = candidate()
    repo = Mock()
    repo.read_blobs.side_effect = lambda tree, paths: (
        dict.fromkeys(paths)
        | {path: call.blobs[path] for path in paths if path in call.blobs}
    )
    view = SimpleNamespace(
        repo=repo,
        snapshot=call.snapshot,
        life=call.story,
        story=call.story.story_id,
        policy=SimpleNamespace(source=SimpleNamespace(digest=call.policy_digest)),
        authority=SimpleNamespace(ports=ServicePorts()),
    )
    decision = _aggregate_close(view, call.edge)
    assert decision.code == "aggregate-required-scope-current"
    assert proof_path in {read.path for read in decision.reads}


def test_usage_rollup_rejects_conflicting_ownership_and_unverified_artifacts():
    from aitm_core.epic_cost import (
        historical_tokens,
        read_usage_report,
        supported_turns,
    )

    until = datetime(2026, 12, 8, tzinfo=UTC)
    first, raw = pinned_usage(12, ".aitm/stories/000/12")
    other, different_owner = pinned_usage(13, ".aitm/stories/000/13")
    assert read_usage_report(12, first, raw[:-1], until) is None
    assert read_usage_report(13, first, raw, until) is None
    assert read_usage_report(12, first, raw, datetime(2026, 12, 6, tzinfo=UTC)) is None
    valid = read_usage_report(12, first, raw, until)
    conflicting = read_usage_report(13, other, different_owner, until)
    assert valid is not None and conflicting is not None
    assert supported_turns([valid, valid]) == (valid.turns, 0)
    assert supported_turns([valid, conflicting]) == ((), 1)
    corrected_path, correction = pinned_usage(
        12,
        ".aitm/stories/000/12",
        revision=2,
        engagement=10**24,
        tokens={"cached_input": -1, "new_input": 300, "output": 50},
    )
    corrected = read_usage_report(12, corrected_path, correction, until)
    assert corrected is not None and corrected.engagement_us is None
    assert supported_turns([valid, corrected]) == ((), 0)

    assert historical_tokens(b"| Codex | 12 | Unknown | 4 | Partial | Unknown |\n") == (
        12,
        None,
        4,
    )


def test_legacy_timing_uses_the_retained_revision_and_ignores_malformed_rows():
    from datetime import timedelta

    from aitm_core.epic_metrics import Subject, _registered_timing

    base = ".aitm/stories/000/12"
    old, new = ("attachments/timing/12-old.json", "attachments/timing/12-new.json")
    active = {
        "observation_id": "turn",
        "actor": "coordinator",
        "kind": "agent-turn",
        "coverage": "complete",
        "start_utc": "2026-12-07T00:00:00Z",
        "end_utc": "2026-12-07T00:02:00Z",
    }
    idle = active | {
        "observation_id": "tool",
        "kind": "idle",
        "start_utc": "2026-12-07T00:00:10Z",
        "end_utc": "2026-12-07T00:00:20Z",
    }

    def receipt(**extra):
        return dumps(
            {"schema": "aitm.story-timing-receipt/v1", "subject": 12, **extra}
        ).encode()

    previous = receipt(observations=[active])
    replacement = receipt(
        observations=[active, idle, idle, active | {"kind": {}}],
        supersedes=sha256(previous).hexdigest(),
    )
    registration = [
        {
            "type": "core.evidence.recorded",
            "data": {
                "kind": "story-timing-receipt",
                "path": relative,
                "sha256": sha256(raw).hexdigest(),
            },
        }
        for relative, raw in [(old, previous), (new, replacement)]
    ]
    effort, spans, paths = _registered_timing(
        Subject(12, b"", None),
        registration,
        {f"{base}/{old}": previous, f"{base}/{new}": replacement},
        datetime(2026, 12, 8, tzinfo=UTC),
        None,
    )
    assert effort == timedelta(seconds=110)
    assert len(spans) == 1 and spans[0][1] - spans[0][0] == timedelta(seconds=10)
    assert paths == [f"{base}/{new}"]


def _verify_native_aggregate(monkeypatch, request, repo, authority, captured, enabled):
    from aitm_core.delivery import aggregate_source as source
    from aitm_core.housekeeping.routes import manifest_path
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.providers.housekeeping import Hold
    from aitm_core.store.git_backend import _Record, _record_path

    op, parent, result = captured
    current = result.snapshot
    record = _Record(
        request_digest=op.request_digest,
        base=parent.revision,
        command=result.command,
        reason=None,
        guards=op.guards,
        preflight=None,
        authorization=result.authorization,
    )
    assert len(record.guards) == 1
    path = _record_path(op.operation_id)
    manifest = manifest_path(request.story, op.operation_id)
    if enabled == "batch":
        assert any(r.path == manifest and r.digest is None for r in op.change.read_set)
        assert request.backend.read(parent, (manifest,))[manifest] is None
        assert any(w.path == manifest for w in op.change.writes)
    else:
        assert all("housekeeping" not in r.path for r in op.change.read_set)
        assert all("housekeeping" not in w.path for w in op.change.writes)
        raw = request.backend.read(parent, (manifest,))[manifest]
        assert bool(raw) == enabled
    terminal = next(
        e
        for e in source._events(
            request.backend.read(current, (story_event_path(request.story),))[
                story_event_path(request.story)
            ]
        )
        if e.type == "core.state.changed" and e.operation_id == op.operation_id
    )
    done = SimpleNamespace(
        policy=request.policy_digest,
        operation=op.operation_id,
        event=terminal.id,
        phase="done",
        sequence=terminal.sequence,
    )
    inventory = SimpleNamespace(
        commit=current.revision,
        cycle_first_sequence=1,
        boundaries=[done],
        policy=request.policy_digest,
        lifecycle_state=request.profile.lifecycle.terminal,
    )
    admitted = source.DeliverySourceResult.model_construct(
        inventory=inventory,
        workflow_digest=request.profile.source.digest,
        store_uuid=current.store,
    )
    monkeypatch.setattr(source, "_read_installed", lambda *a, **kw: admitted)
    monkeypatch.setattr(
        source, "aggregate_children", lambda call: GuardDecision("pass", source.CURRENT)
    )
    monkeypatch.setattr(
        source, "pin_aggregate_scope", lambda call: source.PinnedScope({}, {}, {}, ())
    )
    monkeypatch.setattr(source, "delivery_evidence_paths", lambda *args: ())
    missing = False

    def read(tree, paths):
        snap = current if tree == current.tree else parent
        blobs = dict(request.backend.read(snap, paths))
        if path in paths and tree == current.tree:
            blobs[path] = record.model_dump_json().encode()
        if missing and manifest in paths:
            blobs[manifest] = None
        return blobs

    repo.read_blobs.side_effect = read
    repo.has_regular_blob.return_value = True
    install = SimpleNamespace(repository=repo)
    native = source.read_aggregate_close(install, request.story)
    build = Mock(wraps=source.build_report)
    monkeypatch.setattr(source, "build_report", build)
    source.verify_aggregate_close_request(install, native, authority.owner)
    assert build.call_args.args[-1] == (
        datetime.fromtimestamp(5400, UTC)
        if enabled
        else datetime.fromisoformat(terminal.ts)
    )
    if enabled:
        missing = True
        with pytest.raises(Hold):
            source.read_aggregate_close(install, request.story)
