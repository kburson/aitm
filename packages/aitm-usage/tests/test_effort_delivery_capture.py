from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import pytest

from aitm_usage.effort.delivery_capture import (
    CaptureFault,
    DeliveryRecorder,
    DeliveryScope,
    dispatch_gate,
    run_work,
    verify_bundle,
)

PROJECT = UUID(int=1)


def scope(story=8, cycle=2):
    return DeliveryScope(PROJECT, story, UUID(int=cycle))


def enroll(recorder, stream=None, children=None):
    stream = stream or scope()
    recorder.append(stream, "enroll", "owner", "enroll", children=children or [])
    recorder.append(
        stream, "pickup", "owner", "phase", phase="active", source="core:pickup"
    )


def test_cold_handoff_after_durable_notification_and_exact_reply(tmp_path):
    database = tmp_path / "delivery.sqlite"
    recorder = DeliveryRecorder(database)
    enroll(recorder)
    seen = []

    def notify():
        assert recorder.status(scope())["request"] == "input:1"
        seen.append("notify")
        return True

    dispatch_gate(
        recorder,
        scope(),
        "open",
        "owner",
        "block",
        notify,
        request="input:1",
        source="codex:request",
    )
    reopened = DeliveryRecorder(database)
    with pytest.raises(CaptureFault, match="blocked"):
        reopened.append(
            scope(),
            "blocked-agent",
            "owner",
            "work-start",
            operation="new",
            role="agent",
            source="codex:turn",
        )
    reopened.append(scope(), "handoff", "owner", "transfer", successor="next")
    with pytest.raises(CaptureFault, match="assignment"):
        dispatch_gate(
            reopened,
            scope(),
            "obsolete",
            "owner",
            "decision",
            lambda: seen.append("obsolete"),
            request="input:1",
            disposition="reply",
            source="codex:reply",
        )

    def resume():
        assert reopened.status(scope())["request"] == "input:1"
        seen.append("resume")
        return True

    assert dispatch_gate(
        reopened,
        scope(),
        "reply",
        "next",
        "decision",
        resume,
        request="input:1",
        disposition="reply",
        source="codex:reply",
    )
    assert not dispatch_gate(
        reopened,
        scope(),
        "reply",
        "next",
        "decision",
        resume,
        request="input:1",
        disposition="reply",
        source="codex:reply",
    )
    assert seen == ["notify", "resume"]
    assert reopened.status(scope())["request"] is None


def test_failed_forward_keeps_a_pending_intent_and_prevents_done(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    enroll(recorder)

    def lose_ack():
        raise RuntimeError("transport failed")

    with pytest.raises(RuntimeError, match="transport"):
        dispatch_gate(
            recorder,
            scope(),
            "open",
            "owner",
            "block",
            lose_ack,
            request="one",
            source="codex:request",
        )
    assert not dispatch_gate(
        recorder,
        scope(),
        "open",
        "owner",
        "block",
        lambda: pytest.fail("duplicate callback"),
        request="one",
        source="codex:request",
    )
    with pytest.raises(CaptureFault, match="unfinished"):
        recorder.append(
            scope(), "done", "owner", "done", source="core:close", children=[]
        )
    with pytest.raises(CaptureFault, match="pending"):
        recorder.append(scope(), "transfer", "owner", "transfer", successor="next")
    assert recorder.status(scope())["request"] == "one"


def test_duplicate_claim_has_one_owner_and_original_timestamp(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    enroll(recorder)

    def append():
        return recorder.append(
            scope(),
            "start",
            "owner",
            "work-start",
            operation="op",
            role="tool",
            source="local:op",
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: append(), range(2)))
    assert sorted(x.created for x in results) == [False, True]
    assert results[0].record == results[1].record
    with pytest.raises(CaptureFault, match="changed bytes"):
        recorder.append(
            scope(),
            "start",
            "owner",
            "work-start",
            operation="op",
            role="tool",
            source="local:other",
        )


def test_roles_preserve_auxiliary_work_and_block_only_primary(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    stream = scope()
    recorder.append(stream, "enroll", "owner", "enroll", children=[])
    recorder.append(
        stream, "ready", "owner", "phase", phase="ready", source="core:ready"
    )
    with pytest.raises(CaptureFault, match="parked"):
        recorder.append(
            stream,
            "start",
            "owner",
            "work-start",
            operation="op",
            role="agent",
            source="codex:turn",
        )
    recorder.append(
        stream, "pickup", "owner", "phase", phase="active", source="core:pickup"
    )
    recorder.append(
        stream,
        "start",
        "owner",
        "work-start",
        operation="op",
        role="tool",
        source="local:tool",
    )
    dispatch_gate(
        recorder,
        stream,
        "b",
        "owner",
        "block",
        lambda: True,
        request="rq",
        source="codex:req",
    )
    with pytest.raises(CaptureFault, match="request"):
        recorder.append(
            stream, "extra", "owner", "block", request="rq2", source="codex:req2"
        )
    recorder.append(
        stream,
        "stop",
        "owner",
        "work-end",
        operation="op",
        outcome="exited",
        exit_code=0,
    )
    dispatch_gate(
        recorder,
        stream,
        "r",
        "owner",
        "decision",
        lambda: True,
        request="rq",
        disposition="cancel",
        source="codex:cancel",
    )
    recorder.append(stream, "done", "owner", "done", source="core:done", children=[])
    verified = verify_bundle(recorder.bundle(stream), recorder.checkpoint(stream))
    assert [event["kind"] for event in verified][-5:] == [
        "block-observed",
        "work-end",
        "decision",
        "decision-observed",
        "done",
    ]


def test_epic_roster_pins_closed_cycle_and_bundle_detects_tampering(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    child = scope(8, 3)
    reopened_child = scope(8, 4)
    epic = scope(10)
    for stream in (child, reopened_child):
        enroll(recorder, stream)
        recorder.append(
            stream, "done", "owner", "done", source="core:child", children=[]
        )
    enroll(recorder, epic, [child.wire()])
    child_checkpoint = recorder.checkpoint(child)
    with pytest.raises(CaptureFault, match="child"):
        recorder.append(epic, "done", "owner", "done", source="core:epic", children=[])
    with pytest.raises(CaptureFault, match="child"):
        recorder.append(
            epic,
            "done",
            "owner",
            "done",
            source="core:epic",
            children=[recorder.checkpoint(reopened_child)],
        )
    wrong_pin = dict(child_checkpoint, digest="0" * 64)
    with pytest.raises(CaptureFault, match="child"):
        recorder.append(
            epic, "done", "owner", "done", source="core:epic", children=[wrong_pin]
        )
    recorder.append(
        epic, "done", "owner", "done", source="core:epic", children=[child_checkpoint]
    )
    export = recorder.bundle(epic)
    checkpoint = recorder.checkpoint(epic)
    with pytest.raises(CaptureFault, match="child"):
        verify_bundle(export, checkpoint, [recorder.checkpoint(reopened_child)])
    rows = verify_bundle(export, checkpoint, [child_checkpoint])
    assert rows[-1]["facts"]["children"] == [child_checkpoint]
    with pytest.raises(CaptureFault, match="checkpoint"):
        verify_bundle(
            export.replace(b"core:epic", b"core:fake"), checkpoint, [child_checkpoint]
        )


def test_clock_regression_is_retained_and_seal_fails(tmp_path):
    stamps = iter((8, 7, 9))
    recorder = DeliveryRecorder(
        tmp_path / "delivery.sqlite", clock=lambda: next(stamps)
    )
    enroll(recorder)
    assert recorder.status(scope())["clock_fault"]
    with pytest.raises(CaptureFault, match="clock"):
        recorder.append(
            scope(), "done", "owner", "done", source="core:close", children=[]
        )


def test_process_failure_and_replay_do_not_launch_again(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    enroll(recorder)
    command = [str(tmp_path / "missing-executable")]
    first = run_work(recorder, scope(), "once", "owner", "tool", "local:test", command)
    assert (first.outcome, first.exit_code, first.replay) == (
        "spawn-failed",
        127,
        False,
    )
    replay = run_work(recorder, scope(), "once", "owner", "tool", "local:test", command)
    assert (replay.outcome, replay.exit_code, replay.replay) == (
        "spawn-failed",
        127,
        True,
    )
    recorder.append(scope(), "done", "owner", "done", source="core:done", children=[])
    rows = verify_bundle(recorder.bundle(scope()), recorder.checkpoint(scope()))
    assert rows[-2]["facts"]["outcome"] == "spawn-failed"


def test_missing_middle_and_terminal_fail_even_with_retained_prefix(tmp_path):
    import json

    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    enroll(recorder)
    recorder.append(scope(), "done", "owner", "done", source="core:done", children=[])
    expected = recorder.checkpoint(scope())
    original = recorder.bundle(scope())
    original_rows = verify_bundle(original, expected)
    for index in (1, 2):
        evidence = json.loads(original)
        evidence["events"].pop(index)
        partial = json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()
        with pytest.raises(CaptureFault, match="sequence|checkpoint"):
            verify_bundle(partial, expected)
        reopened = DeliveryRecorder(tmp_path / "delivery.sqlite")
        recovered = reopened.bundle(scope())
        assert reopened.checkpoint(scope()) == expected
        assert recovered == original
        assert verify_bundle(recovered, expected) == original_rows


def test_installed_cli_record_export_and_independent_verify(tmp_path, capsys):
    import json

    from aitm_usage.effort.cli import main

    database = tmp_path / "producer.sqlite"
    base = [
        "--database",
        str(database),
        "--project",
        str(PROJECT),
        "delivery",
        "--story",
        "8",
        "--cycle",
        str(scope().cycle),
    ]
    assert (
        main(
            [*base, "record", "enroll", "owner", "enroll", "--facts", '{"children":[]}']
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["record"]["sequence"] == 1
    assert (
        main(
            [
                *base,
                "record",
                "pickup",
                "owner",
                "phase",
                "--facts",
                '{"phase":"active","source":"core:pickup"}',
            ]
        )
        == 0
    )
    assert (
        main(
            [
                *base,
                "record",
                "done",
                "owner",
                "done",
                "--facts",
                '{"children":[],"source":"core:done"}',
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert main([*base, "checkpoint"]) == 0
    expected = tmp_path / "observer.json"
    expected.write_text(capsys.readouterr().out)
    assert main([*base, "export"]) == 0
    bundle = tmp_path / "export.json"
    bundle.write_text(capsys.readouterr().out)
    assert main([*base, "verify", str(bundle), str(expected)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == {
        "managed_capture": "verified",
        "events": 3,
        "external_qualification": "unverified",
    }


def test_backwards_done_preserves_fault_across_restart(tmp_path):
    clock = iter((10, 12, 11))
    database = tmp_path / "producer.sqlite"
    recorder = DeliveryRecorder(database, clock=lambda: next(clock))
    enroll(recorder)
    with pytest.raises(CaptureFault, match="clock"):
        recorder.append(
            scope(), "done", "owner", "done", source="core:close", children=[]
        )
    cold = DeliveryRecorder(database)
    assert cold.status(scope())["clock_fault"]
    with pytest.raises(CaptureFault, match="clock"):
        cold.append(scope(), "done", "owner", "done", source="core:close", children=[])


def test_cli_rejects_control_fields_in_facts(tmp_path, capsys):
    from aitm_usage.effort.cli import main

    code = main(
        [
            "--database",
            str(tmp_path / "producer.sqlite"),
            "--project",
            str(PROJECT),
            "delivery",
            "--story",
            "8",
            "--cycle",
            str(scope().cycle),
            "record",
            "e1",
            "owner",
            "enroll",
            "--facts",
            '{"scope":55,"children":[]}',
        ]
    )
    assert code == 2
    assert "invalid delivery event" in capsys.readouterr().err


def test_unrelated_event_cannot_claim_managed_ack_identity(tmp_path):
    recorder = DeliveryRecorder(tmp_path / "producer.sqlite")
    enroll(recorder)
    with pytest.raises(CaptureFault, match="reserved"):
        recorder.append(
            scope(), "gate:observed", "owner", "transfer", successor="other"
        )
    with pytest.raises(CaptureFault, match="reserved"):
        recorder.append(scope(), "command:end", "owner", "transfer", successor="other")
    assert dispatch_gate(
        recorder,
        scope(),
        "gate",
        "owner",
        "block",
        lambda: True,
        request="pending",
        source="fixture:req",
    )


def test_single_open_cycle_per_project_story(tmp_path):
    database = tmp_path / "producer.sqlite"
    recorder = DeliveryRecorder(database)
    enroll(recorder, scope(8, 2))
    new_cycle = scope(8, 3)
    with pytest.raises(CaptureFault, match="open cycle"):
        DeliveryRecorder(database).append(
            new_cycle, "enroll", "owner", "enroll", children=[]
        )
    recorder.append(
        scope(8, 2), "done", "owner", "done", source="core:first", children=[]
    )
    assert recorder.append(new_cycle, "enroll", "owner", "enroll", children=[]).created


def test_async_client_uses_awaitable_boundary_without_stranding_intent(tmp_path):
    import asyncio
    import sys

    from aitm_usage.effort.delivery_capture import run_work_async

    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    enroll(recorder)
    args = (
        recorder,
        scope(),
        "op",
        "owner",
        "tool",
        "local:op",
        [sys.executable, "-c", "import sys; sys.stderr.write('x'*131072)"],
    )

    async def drive():
        with pytest.raises(CaptureFault, match="run_work_async"):
            run_work(*args)
        assert recorder.status(scope())["pending_work"] == []
        result = await run_work_async(*args)
        assert (result.outcome, result.exit_code) == ("exited", 0)

    asyncio.run(drive())


def test_done_refuses_bundle_that_exceeds_limit_after_array_overhead(
    tmp_path, monkeypatch
):
    from aitm_usage.effort import delivery_capture as capture

    recorder = DeliveryRecorder(tmp_path / "producer.sqlite", clock=lambda: 100)
    stream = scope()
    enroll(recorder, stream)
    # Populate an already valid stream directly to avoid quadratic setup work
    # through append. The public Done, status, checkpoint and verify paths are real.
    with recorder._connect(write=True) as db:
        rows = recorder._records(db, stream)
        for index in range(520):
            operation = f"tool-{index}"
            for kind, facts in (
                (
                    "work-start",
                    {"operation": operation, "role": "tool", "source": "tool:fixture"},
                ),
                (
                    "work-end",
                    {"operation": operation, "outcome": "exited", "exit_code": 0},
                ),
            ):
                row = {
                    "scope": stream.wire(),
                    "id": f"{kind}-{index}",
                    "assignment": "owner",
                    "kind": kind,
                    "facts": facts,
                    "sequence": len(rows) + 1,
                    "utc_ms": 100,
                }
                rows.append(row)
                db.execute(
                    "INSERT INTO delivery_events VALUES (?,?,?,?)",
                    (
                        recorder._key(stream),
                        row["sequence"],
                        row["id"],
                        capture._canonical(row),
                    ),
                )
    terminal = {
        "scope": stream.wire(),
        "id": "finish",
        "assignment": "owner",
        "kind": "done",
        "facts": {"source": "core:done", "children": []},
        "sequence": len(rows) + 1,
        "utc_ms": 100,
    }
    former_limit = sum(len(capture._canonical(row)) for row in [*rows, terminal]) + 1024
    with monkeypatch.context() as patch:
        patch.setattr(capture, "MAX_BUNDLE", former_limit)
        with pytest.raises(CaptureFault, match="size limit"):
            recorder.append(
                stream, "finish", "owner", "done", source="core:done", children=[]
            )
        with pytest.raises(CaptureFault, match="no terminal"):
            recorder.checkpoint(stream)
        assert recorder.status(stream)["phase"] == "active"
    recorder.append(stream, "finish", "owner", "done", source="core:done", children=[])
    assert (
        len(verify_bundle(recorder.bundle(stream), recorder.checkpoint(stream)))
        == len(rows) + 1
    )


def test_declared_outcome_cannot_complete_supervised_work(tmp_path):
    import asyncio
    import sys

    from aitm_usage.effort.delivery_capture import run_work_async

    database = tmp_path / "producer.sqlite"
    recorder = DeliveryRecorder(database)
    enroll(recorder)
    release = tmp_path / "release"
    command = [
        sys.executable,
        "-c",
        "from pathlib import Path; import time, sys\n"
        "while not Path(sys.argv[1]).is_file(): time.sleep(0.02)\n"
        "raise SystemExit(7)",
        str(release),
    ]
    args = (recorder, scope(), "owned", "owner", "tool", "supervisor:fixture", command)

    async def drive():
        task = asyncio.create_task(run_work_async(*args))
        try:
            async with asyncio.timeout(10):
                while recorder.status(scope())["pending_work"] != ["owned"]:
                    await asyncio.sleep(0.01)
            separate = DeliveryRecorder(database)
            for identity in ("owned:end", "invented-end"):
                with pytest.raises(CaptureFault, match="supervis"):
                    separate.append(
                        scope(),
                        identity,
                        "owner",
                        "work-end",
                        operation="owned",
                        outcome="exited",
                        exit_code=0,
                    )
            with pytest.raises(CaptureFault, match="unfinished"):
                separate.append(
                    scope(), "finish", "owner", "done", source="core:done", children=[]
                )
        finally:
            release.touch()
            result = await task
        assert result.exit_code == 7
        assert (await run_work_async(*args)).exit_code == 7

    asyncio.run(drive())
    recorder.append(scope(), "finish", "owner", "done", source="core:done", children=[])
    assert (
        len(verify_bundle(recorder.bundle(scope()), recorder.checkpoint(scope()))) == 5
    )


def test_declared_observations_cannot_complete_managed_user_gates(tmp_path):
    database = tmp_path / "delivery.sqlite"
    recorder = DeliveryRecorder(database)
    alternate = DeliveryRecorder(database)
    enroll(recorder)
    for kind, request, facts in (
        ("block", "pending-notification", {}),
        ("decision", "pending-resume", {"disposition": "reply"}),
    ):
        stream = scope() if kind == "block" else scope(9)
        if kind == "decision":
            enroll(recorder, stream)
            assert dispatch_gate(
                recorder,
                stream,
                "open",
                "owner",
                "block",
                lambda: True,
                request=request,
                source="fixture:user",
            )
        assert dispatch_gate(
            recorder,
            stream,
            "gate",
            "owner",
            kind,
            lambda: False,
            request=request,
            source="fixture:user",
            **facts,
        )
        intent = "gate:forward"
        for candidate in ("gate", intent):
            with pytest.raises(CaptureFault, match="reserved"):
                alternate.append(
                    stream,
                    candidate + ":observed",
                    "owner",
                    kind + "-observed",
                    request=request,
                    intent=candidate,
                )
        for candidate in ("gate", intent):
            with pytest.raises(CaptureFault, match="intent|supervisor"):
                alternate.append(
                    stream,
                    "declared",
                    "owner",
                    kind + "-observed",
                    request=request,
                    intent=candidate,
                )
        assert alternate.status(stream)["pending_forward"]
        with pytest.raises(CaptureFault, match="unfinished"):
            alternate.append(
                stream, "done", "owner", "done", source="core:close", children=[]
            )


def test_legacy_gate_receipts_remain_verifiable_for_transport(tmp_path):
    from aitm_usage.effort.delivery_capture import _encode_bundle, _seal

    recorder = DeliveryRecorder(tmp_path / "delivery.sqlite")
    stream = scope()
    enroll(recorder)
    recorder.append(
        stream, "open", "owner", "block", request="one", source="legacy:user"
    )
    notification = recorder.append(
        stream,
        "declared-notification",
        "owner",
        "block-observed",
        request="one",
        intent="open",
    )
    recorder.append(
        stream,
        "reply",
        "owner",
        "decision",
        request="one",
        source="legacy:user",
        disposition="reply",
    )
    response = recorder.append(
        stream,
        "declared-response",
        "owner",
        "decision-observed",
        request="one",
        intent="reply",
    )
    recorder.append(stream, "done", "owner", "done", source="core:close", children=[])
    events = list(verify_bundle(recorder.bundle(stream), recorder.checkpoint(stream)))
    # The original pilot producer used this observation ID for an unmarked intent.
    events[notification.record["sequence"] - 1]["id"] = "open:observed"
    events[response.record["sequence"] - 1]["id"] = "reply:observed"
    checkpoint = _seal(stream, events)
    assert list(verify_bundle(_encode_bundle(checkpoint, events), checkpoint)) == events


def test_lost_unblock_ack_is_held_after_controller_restart(tmp_path):
    database = tmp_path / "delivery.sqlite"
    recorder = DeliveryRecorder(database)
    enroll(recorder)
    assert dispatch_gate(
        recorder,
        scope(),
        "ask",
        "owner",
        "block",
        lambda: True,
        request="decision-1",
        source="codex:request",
    )
    forwarded = []

    def forward_once():
        forwarded.append("decision-1")
        raise OSError("lost acknowledgment")

    facts = {"request": "decision-1", "disposition": "reply", "source": "codex:reply"}
    with pytest.raises(OSError, match="lost acknowledgment"):
        dispatch_gate(
            recorder, scope(), "resume", "owner", "decision", forward_once, **facts
        )

    restarted = DeliveryRecorder(database)
    assert not dispatch_gate(
        restarted,
        scope(),
        "resume",
        "owner",
        "decision",
        lambda: pytest.fail("unblock was forwarded twice"),
        **facts,
    )
    assert forwarded == ["decision-1"]
    status = restarted.status(scope())
    assert (status["request"], status["pending_forward"]) == ("decision-1", True)
    with pytest.raises(CaptureFault, match="unfinished"):
        restarted.append(
            scope(), "done", "owner", "done", source="core:done", children=[]
        )
    with pytest.raises(CaptureFault, match="checkpoint"):
        restarted.checkpoint(scope())


def test_reconciles_durable_unblock_without_forwarding_again(tmp_path):
    import sqlite3

    from aitm_usage.effort.delivery_capture import (
        GateObservation,
        gate_intent_digest,
        recover_gate,
    )

    delivery = tmp_path / "delivery.sqlite"
    effects = tmp_path / "independent-endpoint.sqlite"
    with sqlite3.connect(effects) as db:
        db.execute("CREATE TABLE observed (intent TEXT PRIMARY KEY, at_ms INTEGER)")
    time_ms = [10]
    recorder = DeliveryRecorder(delivery, clock=lambda: time_ms[0])
    enroll(recorder)
    assert dispatch_gate(
        recorder,
        scope(),
        "ask",
        "owner",
        "block",
        lambda: True,
        request="decision-1",
        source="codex:request",
    )
    time_ms[0] = 20
    operation = "resume:forward"

    def commit_effect():
        intent = recorder._event(scope(), operation)
        with sqlite3.connect(effects) as db:
            db.execute(
                "INSERT INTO observed VALUES (?, ?)", (gate_intent_digest(intent), 22)
            )
        raise OSError("acknowledgment lost")

    facts = {"request": "decision-1", "disposition": "reply", "source": "codex:reply"}
    with pytest.raises(OSError, match="acknowledgment lost"):
        dispatch_gate(
            recorder, scope(), "resume", "owner", "decision", commit_effect, **facts
        )

    time_ms[0] = 40
    restarted = DeliveryRecorder(delivery, clock=lambda: time_ms[0])
    assert restarted.status(scope())["pending_forward"] is True
    with pytest.raises(CaptureFault, match="checkpoint"):
        restarted.checkpoint(scope())
    assert not recover_gate(restarted, scope(), "resume", lambda _: None)

    def observe(intent):
        digest = gate_intent_digest(intent)
        with sqlite3.connect(effects) as db:
            ((at_ms,),) = db.execute(
                "SELECT at_ms FROM observed WHERE intent=?", (digest,)
            )
        return GateObservation(digest, at_ms)

    with pytest.raises(CaptureFault, match="receipt"):
        recover_gate(
            restarted, scope(), "resume", lambda _: GateObservation("f" * 64, 22)
        )
    assert recover_gate(restarted, scope(), "resume", observe)
    assert not recover_gate(restarted, scope(), "resume", observe)
    assert restarted.status(scope())["request"] is None
    time_ms[0] = 50
    restarted.append(scope(), "done", "owner", "done", source="core:done", children=[])
    expected = restarted.checkpoint(scope())
    original = restarted.bundle(scope())
    assert not recover_gate(restarted, scope(), "resume", observe)
    assert restarted.checkpoint(scope()) == expected
    assert restarted.bundle(scope()) == original
    observed = next(
        row
        for row in verify_bundle(original, expected)
        if row["kind"] == "decision-observed"
    )
    assert (observed["facts"]["observed_ms"], observed["utc_ms"]) == (22, 40)
    with sqlite3.connect(effects) as db:
        assert db.execute("SELECT COUNT(*) FROM observed").fetchone() == (1,)


def test_epic_seals_independent_child_producer_checkpoints(tmp_path):
    root, child = scope(8, 20), scope(9, 30)
    parent_producer = DeliveryRecorder(tmp_path / "parent.sqlite")
    child_producer = DeliveryRecorder(tmp_path / "child.sqlite")
    enroll(parent_producer, root, children=[child.wire()])
    enroll(child_producer, child)
    with pytest.raises(CaptureFault, match="checkpoint"):
        parent_producer.finish_aggregate(
            root, "done", "owner", "core:root", child_producer.checkpoint
        )
    child_producer.append(
        child, "done", "owner", "done", source="core:child", children=[]
    )
    exact = child_producer.checkpoint(child)

    def foreign_scope(stream):
        assert stream == child
        return {**exact, "scope": scope(9, 31).wire()}

    with pytest.raises(CaptureFault, match="enrolled roster"):
        parent_producer.finish_aggregate(
            root, "done", "owner", "core:root", foreign_scope
        )
    seal = parent_producer.finish_aggregate(
        root, "done", "owner", "core:root", child_producer.checkpoint
    )
    replay = parent_producer.finish_aggregate(
        root, "done", "owner", "core:root", child_producer.checkpoint
    )
    assert seal.created and not replay.created and seal.record == replay.record
    bundle = parent_producer.bundle(root)
    expected = parent_producer.checkpoint(root)
    verify_bundle(bundle, expected, (exact,))
    with pytest.raises(CaptureFault, match="checkpoint readback"):
        verify_bundle(bundle, expected, ({**exact, "digest": "0" * 64},))
