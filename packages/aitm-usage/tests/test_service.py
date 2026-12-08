import json
import os
import sys
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest
from scanner_policy_cases import NativeTranscriptFiles
from test_accounting import reference_rates as reference_rates
from test_ledger import _LedgerRows, _memory_ledger

from aitm_usage import cli, service
from aitm_usage import ledger as ledger_module
from aitm_usage.ledger import Ledger
from aitm_usage.scopes import InboxDrain
from aitm_usage.types import (
    LedgerBatch,
    LedgerView,
    Provider,
    ProviderCheckpoint,
    Revision,
    SourceCheckpoint,
    SourceCursor,
    UsageObservation,
    _encode,
)

PROJECT = UUID(int=920)
CUTOFF = "2026-11-09T16:00:00+00:00"
FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def project(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("aitm_usage.ledger._control_root", lambda: tmp_path / "control")
    root = tmp_path / "state"
    sources, checkout = tmp_path / "sources", tmp_path / "checkout-private"
    sources.mkdir()
    checkout.mkdir()
    config = tmp_path / "registration-input.json"
    config.write_text(
        json.dumps(
            {
                "project_id": str(PROJECT),
                "source_roots": [str(sources)],
                "checkout_anchors": [str(checkout)],
                "cutoff": CUTOFF,
            }
        )
    )

    def command(*args, expected=0):
        monkeypatch.setattr(sys, "argv", ["aitm-usage", "--project", str(root), *args])
        result = cli.main()
        output = capsys.readouterr()
        assert result == expected, output.err
        return json.loads(output.out) if output.out else output.err

    return root, sources, checkout, config, command


def _fixtures(sources, checkout, *, partial=False):
    for provider in ("codex", "claude"):
        data = (FIXTURES / provider / "usage.jsonl").read_bytes()
        data = data.replace(b"CHECKOUT", os.fsencode(checkout))
        (sources / f"{provider}.jsonl").write_bytes(
            data + (b'{"private":"unfinished' if partial else b"")
        )


@pytest.fixture
def collector_policy(monkeypatch, reference_rates):
    native = NativeTranscriptFiles(monkeypatch)
    ledger = replace(
        _memory_ledger(ledger_module, PROJECT, b"c" * 32), _writer=object()
    )
    cutoff = datetime.fromisoformat(CUTOFF)
    private_files = {}
    view = LedgerView(PROJECT, 0, (), ())
    directory = object()
    read_view, write_batch = Ledger.as_of, Ledger._apply
    directory_available = service._directory_available

    def configure(**changes):
        nonlocal view
        config = service._Config(
            PROJECT, (str(native.root),), (str(native.checkout),), cutoff, (), (), ()
        )
        config = replace(config, **changes)
        private_files[service.REGISTRATION_NAME] = _encode(
            config, service._Config
        ).encode()
        view = LedgerView(
            PROJECT, 1, (service._registration_revision(ledger, config),), ()
        )

    def commit_revisions(*revisions):
        nonlocal view
        view = replace(
            view, sequence=view.sequence + 1, revisions=(*view.revisions, *revisions)
        )

    def apply(writer, batch):
        nonlocal view
        assert writer is ledger
        checkpoints = {item.cursor.source_ref: item for item in view.checkpoints}
        if batch.checkpoint is not None:
            key = batch.checkpoint.cursor.source_ref
            assert checkpoints.get(key) == batch.prior_checkpoint
            checkpoints[key] = batch.checkpoint
        view = LedgerView(
            PROJECT,
            view.sequence + 1,
            (*view.revisions, *batch.revisions),
            tuple(checkpoints.values()),
        )
        return view.sequence

    def read_private(pinned, name):
        assert pinned is directory
        return private_files.get(name)

    def publish(pinned, name, data, *, replace_pending):
        assert pinned is directory and name == service.STATUS_NAME and replace_pending
        private_files[name] = data

    def open_ledger(path, project_id):
        assert (path, project_id) == (ledger.root, PROJECT)
        return ledger

    monkeypatch.setattr(Ledger, "open", staticmethod(open_ledger))
    monkeypatch.setattr(Ledger, "as_of", lambda writer: view)
    monkeypatch.setattr(Ledger, "writer", lambda writer: nullcontext(writer))
    monkeypatch.setattr(Ledger, "require_writer", lambda writer: None)
    monkeypatch.setattr(Ledger, "_apply", apply)
    monkeypatch.setattr(
        service, "_directory_available", lambda path: path == native.root
    )
    monkeypatch.setattr(service, "_pin_directory", lambda _: nullcontext(directory))
    monkeypatch.setattr(service, "_read_private", read_private)
    monkeypatch.setattr(service, "_private_child", lambda *a, **k: nullcontext(None))
    monkeypatch.setattr(service, "drain_inbox", lambda *a: InboxDrain())
    monkeypatch.setattr(service, "_abandoned_publications", lambda _: 0)
    monkeypatch.setattr(service, "_publish", publish)
    monkeypatch.setattr(service, "load_rate_card", lambda: reference_rates)
    monkeypatch.setattr(service, "version", lambda _: "1.2.3")
    monkeypatch.setattr(
        service, "platform", SimpleNamespace(python_version=lambda: "3.13.9")
    )
    monkeypatch.setattr(service, "os", SimpleNamespace(getpid=lambda: 123))
    clock = Mock(wraps=datetime)
    clock.now.return_value = cutoff
    monkeypatch.setattr(service, "datetime", clock)

    def collect():
        service.collect_once(service.load_registration(ledger), ledger)
        return status()

    def status():
        return service.status_report(ledger.root, ledger)

    def use_ledger_rows():
        rows = _LedgerRows(ledger.identity, ledger_module.APPLICATION_ID, ())
        monkeypatch.setattr(Ledger, "as_of", read_view)
        monkeypatch.setattr(Ledger, "_apply", write_batch)
        monkeypatch.setattr(Ledger, "reader", lambda _: rows.connect(write=False))
        monkeypatch.setattr(
            Ledger, "_write_transaction", lambda _: rows.connect(write=True)
        )
        ledger.apply(LedgerBatch(view.revisions))
        return rows, private_files

    return SimpleNamespace(
        native=native,
        ledger=ledger,
        configure=configure,
        collect=collect,
        status=status,
        clock=clock,
        commit_revisions=commit_revisions,
        use_ledger_rows=use_ledger_rows,
        directory_available=directory_available,
    )


@pytest.fixture
def anchor_policy(collector_policy, monkeypatch, capsys):
    from aitm_usage import scopes

    case = collector_policy
    ledger, native = case.ledger, case.native
    added = native.checkout.with_name("added-private-anchor")
    native.checkout_paths.add(added)
    native.write(native.root / "codex.jsonl", _codex_transcript(added))
    case.configure()
    rows, project_files = case.use_ledger_rows()
    anchors = ledger.root / service.ANCHORS_NAME
    inbox = ledger.root / scopes.INBOX_NAME
    acks = inbox / scopes.ACKS_NAME
    files = {ledger.root: project_files}

    def pin(path):
        assert path in files
        return nullcontext(SimpleNamespace(path=path, fd=path, check=Mock()))

    def child(parent, name, *, create):
        path = parent.path / name
        if create:
            files.setdefault(path, {})
        return pin(path) if path in files else nullcontext(None)

    def publish(directory, name, data, *, replace_pending=False):
        entries = files[directory.path]
        if name in entries and not replace_pending:
            return False
        entries[name] = data
        return True

    def unlink(directory, name):
        del files[directory][name]

    class ObservedDirectory:
        def __init__(self, path):
            self.path = path

        def resolve(self, *, strict):
            assert strict
            if self.path != native.root and self.path not in native.checkout_paths:
                raise FileNotFoundError(self.path)
            return self

        def is_dir(self):
            return True

    for module in (scopes, service):
        monkeypatch.setattr(module, "_pin_directory", pin)
        monkeypatch.setattr(module, "_private_child", child)
        monkeypatch.setattr(module, "_publish", publish)
        monkeypatch.setattr(
            module,
            "_read_private",
            lambda directory, name: files[directory.path].get(name),
        )
    monkeypatch.setattr(scopes, "_publication", lambda _: nullcontext())
    monkeypatch.setattr(
        scopes,
        "_filesystem",
        SimpleNamespace(
            list_entries=lambda fd: tuple(files[fd]),
            unlink_entry_at=unlink,
            sync=Mock(),
        ),
    )
    monkeypatch.setattr(service, "drain_inbox", scopes.drain_inbox)
    monkeypatch.setattr(
        service,
        "_directory_available",
        lambda path: case.directory_available(ObservedDirectory(path)),
    )
    monkeypatch.setattr(
        service,
        "os",
        SimpleNamespace(
            getpid=service.os.getpid,
            R_OK=os.R_OK,
            X_OK=os.X_OK,
            access=lambda directory, mode: mode == os.R_OK | os.X_OK,
        ),
    )
    monkeypatch.setattr(
        service.monitor_registry, "check_legacy_mutation", lambda _: None
    )
    monkeypatch.setattr(cli, "open_project", lambda _: ledger)
    monkeypatch.setattr(cli, "version", lambda _: "1.2.3")

    def committed_revision_sequence(connection, revision, cutoff):
        assert connection.store is rows and not connection.write
        commits, revisions, _ = connection.history
        key = (revision.key.value, revision.revision, _encode(revision, Revision))
        return next(
            (
                sequence
                for ref, number, sequence, data in revisions
                if (ref, number, data) == key
                and sequence <= cutoff
                and (sequence,) in commits
            ),
            None,
        )

    monkeypatch.setattr(
        service, "_committed_revision_sequence", committed_revision_sequence
    )

    def command(*args, expected=0):
        monkeypatch.setattr(
            sys, "argv", ["aitm-usage", "--project", str(ledger.root), *args]
        )
        result = cli.main()
        output = capsys.readouterr()
        assert result == expected, output.err
        return json.loads(output.out) if output.out else output.err

    def proposal(anchor_id):
        path = ledger.root / "input.json"
        raw = json.dumps(
            {
                "command_id": str(anchor_id),
                "project_id": str(PROJECT),
                "checkout": str(added),
            }
        ).encode()

        def open_input(mode):
            assert mode == "rb"
            return BytesIO(raw)

        read_input = service._input

        def read_proposal(actual, model):
            assert actual == path and model is service._AnchorProposal
            return read_input(SimpleNamespace(open=open_input), model)

        monkeypatch.setattr(service, "_input", read_proposal)
        return "source", "add-anchor", "--anchor", str(path), "--json"

    return SimpleNamespace(
        ledger=ledger,
        native=native,
        added=added,
        files=files,
        anchors=anchors,
        inbox=inbox,
        acks=acks,
        rows=rows,
        command=command,
        proposal=proposal,
    )


def _codex_transcript(checkout):
    from test_codex import begin, counter, response, startup, usage

    counts = usage(12, 4)
    return [
        startup(checkout),
        *begin(checkout),
        response("collector-policy-response", counts, counts),
        counter(counts, counts),
    ]


def test_abandoned_publications_counts_names_under_existing_mutex(monkeypatch):
    root = Path("/fixture/private-project")
    project = Mock()
    filesystem = Mock()
    inbox = SimpleNamespace(fd=19, filesystem=filesystem)
    pin = Mock(return_value=nullcontext(project))
    child = Mock(side_effect=(nullcontext(None), nullcontext(inbox)))
    events = []
    names = (
        ".publishing-" + "a" * 32,
        ".publishing-" + "0" * 32,
        ".publishing-" + "A" * 32,
        ".publishing-" + "a" * 31,
        ".publishing-" + "a" * 32 + ".json",
        "receipt.json",
    )

    @contextmanager
    def publication(directory):
        assert directory is inbox
        events.append("lock")
        try:
            yield
        finally:
            events.append("unlock")

    def list_entries(fd):
        assert fd == inbox.fd and events == ["lock"]
        events.append("list")
        return names

    filesystem.list_entries.side_effect = list_entries
    monkeypatch.setattr(service, "_pin_directory", pin)
    monkeypatch.setattr(service, "_private_child", child)
    monkeypatch.setattr(service, "_publication", publication)

    assert service._abandoned_publications(root) == 0
    assert not events
    filesystem.list_entries.assert_not_called()
    assert service._abandoned_publications(root) == 2
    assert events == ["lock", "list", "unlock"]
    filesystem.list_entries.assert_called_once_with(inbox.fd)
    assert len(filesystem.mock_calls) == 1
    for call in child.call_args_list:
        assert call.args == (project, service.INBOX_NAME)
        assert call.kwargs == {"create": False}


def test_service_commands_and_coverage(collector_policy, monkeypatch):
    from datetime import timedelta

    from aitm_usage.rollup import rollup
    from aitm_usage.types import ItemKey, ItemKind

    case = collector_policy
    ledger, native = case.ledger, case.native
    absent_registration = Mock(
        side_effect=AssertionError("an unregistered project attempted a session write")
    )
    with monkeypatch.context() as unregistered:
        unregistered.setattr(service, "_private_child", absent_registration)
        service.remember_claude_session(
            ledger, ledger.pseudonymize("claude-session", "unregistered-test-session")
        )
    assert ledger.as_of().sequence == 0
    absent_registration.assert_not_called()
    case.configure()
    _, private_files = case.use_ledger_rows()
    partial = b'{"private":"unfinished'
    for provider in ("codex", "claude"):
        data = (FIXTURES / provider / "usage.jsonl").read_bytes()
        native.contents[native.root / f"{provider}.jsonl"] = (
            data.replace(b"CHECKOUT", os.fsencode(native.checkout)) + partial
        )
    assert not ledger.as_of().checkpoints
    assert case.status()["heartbeat"] is None
    case.clock.now.return_value += timedelta(minutes=5)
    status = case.collect()
    assert status["heartbeat"] is not None
    assert status["producer_mode"] == "one-shot"
    assert status["producer_pid"] == 123
    heartbeat = datetime.fromisoformat(status["heartbeat"])
    projected = Mock()
    with monkeypatch.context() as status_command:
        status_command.setattr(cli, "open_project", lambda _: ledger)
        status_command.setattr(cli, "status_report", lambda *_: dict(status))
        status_command.setattr(cli, "_print_result", projected)
        status_command.setattr(
            cli,
            "datetime",
            SimpleNamespace(
                now=lambda _: heartbeat + timedelta(seconds=10),
                fromisoformat=datetime.fromisoformat,
            ),
        )
        assert (
            cli._status_command(
                SimpleNamespace(legacy_state_dir=ledger.root, json=True)
            )
            == 0
        )
    payload = projected.call_args.args[0]
    assert (payload["producer_pid"], payload["heartbeat_age_seconds"]) == (123, 10)
    assert status["collector_version"] == "1.2.3"
    assert status["collector_interpreter_version"] == "3.13.9"
    assert not status["read_gap"]
    assert set(status["coverage"]) == {"codex", "claude"}
    assert status["coverage"]["codex"]["quota"] == "unknown"
    assert status["coverage"]["claude"]["quota"] == "unknown"
    assert status["coverage"]["claude"]["actual_spend"] == "unknown"
    assert status["task_quota"] == "unknown"
    assert len(status["sources"]) == 2
    for source in status["sources"]:
        path = native.root / f"{source['provider']}.jsonl"
        assert source["offset"] == len(native.contents[path]) - len(partial)
        assert source["observed_through"] < status["heartbeat"]
        assert source["lag_seconds"] > 0
        assert source["retention_seconds"] is None
    view = ledger.as_of()
    assert {
        row.record.boundary.provider
        for row in view.current
        if isinstance(row.record, UsageObservation)
    } == set(Provider)
    assert str(native.checkout) not in json.dumps(status)

    totals = rollup(ItemKey(ItemKind.ISSUE, 83), view)
    assert totals.direct.observation_count == 0
    assert totals.unattributed.tokens["output_tokens"] == 8
    assert totals.unattributed.unknown_price_count > 0

    with monkeypatch.context() as unavailable:
        unavailable.setattr(service, "_directory_available", lambda _: False)
        _assert_unavailable_root_watermarks(status, case.collect())

    malformed = {
        **json.loads(private_files[service.STATUS_NAME]),
        "producer_pid": "123",
    }
    private_files[service.STATUS_NAME] = json.dumps(
        malformed, separators=(",", ":"), sort_keys=True
    ).encode()
    _assert_malformed_service_status_keeps_watermarks(status, case.status())


def _assert_unavailable_root_watermarks(previous, unavailable):
    assert unavailable["root_gaps"] == 1
    assert unavailable["missing_sources"] == 2
    assert [entry["offset"] for entry in unavailable["sources"]] == [
        entry["offset"] for entry in previous["sources"]
    ]


def _assert_malformed_service_status_keeps_watermarks(previous, rejected):
    assert rejected["producer_mode"] is None and rejected["producer_pid"] is None
    assert rejected["heartbeat"] is None
    assert [entry["offset"] for entry in rejected["sources"]] == [
        entry["offset"] for entry in previous["sources"]
    ]


def test_registration_retry_requires_exact_private_and_typed_authority(
    collector_policy, monkeypatch, capsys
):
    case = collector_policy
    ledger, native = case.ledger, case.native
    _, files = case.use_ledger_rows()
    config = ledger.root / "fixture-config.json"
    data = {
        "project_id": str(PROJECT),
        "source_roots": [str(native.root)],
        "checkout_anchors": [str(native.checkout)],
        "cutoff": CUTOFF,
    }
    altered = {**data, "cutoff": "2026-11-09T15:00:00+00:00"}
    supplied = data
    path_open = Path.open

    def open_config(path, mode, *args, **kwargs):
        if path == config:
            assert mode == "rb" and not args and not kwargs
            return BytesIO(json.dumps(supplied).encode())
        return path_open(path, mode, *args, **kwargs)

    def publish(directory, name, content, *, replace_pending=False):
        assert name == service.REGISTRATION_NAME and not replace_pending
        assert name not in files
        files[name] = content
        return True

    def run(*arguments, expected=0):
        argv = ["aitm-usage", "--project", str(ledger.root), *arguments, "--json"]
        monkeypatch.setattr(sys, "argv", argv)
        assert cli.main() == expected, capsys.readouterr()
        capsys.readouterr()

    monkeypatch.setattr(Path, "open", open_config)
    monkeypatch.setattr(service, "_publish", publish)
    monkeypatch.setattr(
        service, "_path_exists", lambda path: path == ledger.database_path.parent
    )
    monkeypatch.setattr(
        service,
        "_directory_available",
        lambda path: path in (native.root, native.checkout),
    )
    monkeypatch.setattr(service.monitor_registry, "check_legacy_mutation", Mock())
    monkeypatch.setattr(cli, "open_project", lambda _: ledger)
    monkeypatch.setattr(cli, "version", lambda _: "1.2.3")
    register = ("register", "--config", str(config))

    with monkeypatch.context() as patch:
        patch.setattr(
            Ledger, "apply", Mock(side_effect=OSError("interrupted registration"))
        )
        run(*register, expected=1)
    original = files[service.REGISTRATION_NAME]
    assert ledger.as_of().sequence == 0
    run("collect-once", expected=1)
    assert ledger.as_of().sequence == 0

    supplied = altered
    run(*register, expected=1)
    assert files[service.REGISTRATION_NAME] == original
    supplied = data
    run(*register)
    assert ledger.as_of().sequence == 1
    run(*register)
    assert ledger.as_of().sequence == 1
    assert files[service.REGISTRATION_NAME] == original
    files[service.REGISTRATION_NAME] = json.dumps(altered).encode()
    run("collect-once", expected=1)
    assert ledger.as_of().sequence == 1


def _json_file(directory, name, payload):
    path = directory / name
    path.write_text(json.dumps(payload))
    return path


def test_anchor_staging_retry_requires_a_matching_receipt_and_effect(
    anchor_policy, monkeypatch
):
    from aitm_usage import scopes
    from aitm_usage.sources.scan import checkout_anchor_reference
    from aitm_usage.types import (
        LedgerBatch,
        Revision,
        SourceAnchor,
        SourceAnchorCommand,
    )

    case = anchor_policy
    ledger, command, added = case.ledger, case.command, case.added
    anchor_id = UUID(int=921)
    name = f"{anchor_id}.json"
    args = case.proposal(anchor_id)

    def interrupted(*args):
        raise OSError("interrupted after private publication")

    publish = scopes._publish

    def interrupted_inbox(directory, *args, **kwargs):
        if directory.path == case.inbox:
            interrupted()
        return publish(directory, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(scopes, "_publish", interrupted_inbox)
        command(*args, expected=1)
    assert name in case.files[case.anchors]
    command("collect-once", "--json")
    assert not any(
        isinstance(r.record, UsageObservation) for r in ledger.as_of().current
    )

    registration = next(
        r.record
        for r in ledger.as_of().current
        if hasattr(r.record, "configuration_ref")
    )
    payload = SourceAnchorCommand(
        anchor_id,
        PROJECT,
        registration.configuration_ref,
        checkout_anchor_reference(ledger, added),
    )
    with ledger.writer() as writer:
        writer.apply(
            LedgerBatch(
                (
                    Revision(
                        writer.pseudonymize("fixture", "fake-effect"),
                        1,
                        SourceAnchor(
                            payload.command_id,
                            payload.project_id,
                            payload.configuration_ref,
                            payload.anchor_ref,
                        ),
                    ),
                )
            )
        )
    command("collect-once", "--json")
    assert not any(
        isinstance(r.record, UsageObservation) for r in ledger.as_of().current
    )
    assert command(*args)["status"] == "queued"
    assert str(added).encode() not in case.files[case.inbox][name]
    with monkeypatch.context() as patch:
        patch.setattr(scopes, "_acknowledge", interrupted)
        command("collect-once", "--json", expected=1)
    # A fresh poll reconstructs authority from the exact accepted pair and
    # retires the already committed queue item.
    command("collect-once", "--json")
    assert command(*args)["status"] == "accepted"
    assert name not in case.files[case.inbox]
    assert any(isinstance(r.record, UsageObservation) for r in ledger.as_of().current)
    assert all(
        str(added) not in row[-1] for table in case.rows.history[1:] for row in table
    )
    config_cutoff = command("status", "--json")["cutoff"]
    assert config_cutoff == CUTOFF


def test_collection_does_not_scan_after_the_qualifying_drain(
    collector_policy, monkeypatch
):
    from test_codex import (
        SESSION,
        begin,
        counter,
        response,
        startup,
        tool_call,
        tool_output,
        usage,
    )

    from aitm_usage import scopes
    from aitm_usage.rollup import rollup
    from aitm_usage.sources.codex import codex_request_boundary_reference
    from aitm_usage.types import (
        BoundaryKind,
        InboxCommand,
        ItemKey,
        ItemKind,
        MarkerDisposition,
        ScopeMarker,
        WorkPhase,
    )

    case = collector_policy
    ledger, native = case.ledger, case.native
    case.configure()
    checkout = native.checkout
    source = native.root / "codex.jsonl"
    marker_id = UUID(int=922)
    item = ItemKey(ItemKind.ISSUE, 83)
    session = scopes.session_reference(ledger, Provider.CODEX, str(SESSION))
    marker = ScopeMarker(
        marker_id,
        Provider.CODEX,
        session,
        1,
        BoundaryKind.REQUEST,
        codex_request_boundary_reference(ledger, session, marker_id),
        datetime.fromisoformat(CUTOFF),
        item,
        WorkPhase.PLANNING,
        ledger.pseudonymize("test-participant", "private"),
        PROJECT,
        receipt_ref=ledger.pseudonymize("scope-receipt", str(marker_id)),
    )
    marker_path = Path("/fixture/scope.json")
    command = InboxCommand(marker_id, PROJECT, marker)
    observed_size = native.write(source, [startup(checkout)])
    drains = 0

    def race(writer, evidence):
        nonlocal drains
        assert writer is ledger
        drains += 1
        if drains == 1:
            prior_usage, counts, total = usage(8, 2), usage(9, 3), usage(17, 5)
            native.write(
                source,
                [
                    *begin(checkout),
                    tool_call(ledger, marker_path),
                    response("private-before-snapshot", prior_usage, prior_usage),
                    tool_output(marker_id),
                    counter(prior_usage, prior_usage),
                    response("private-after-snapshot", total, counts),
                    counter(total, counts),
                ],
                append=True,
            )
        if drains == 2:
            disposition, _, effects = scopes._evaluate(
                writer, command, writer.as_of(), evidence, {}
            )
            assert disposition is MarkerDisposition.ACCEPTED
            assert effects
            case.commit_revisions(*effects)
        return InboxDrain()

    monkeypatch.setattr(service, "drain_inbox", race)
    case.collect()
    first = ledger.as_of()
    assert first.checkpoints[0].cursor.offset == observed_size
    assert not any(isinstance(r.record, UsageObservation) for r in first.current)

    deferred = case.collect()
    # The admitted selector changed in the qualifying drain. Discard the
    # pre-change projection and defer until a new pre-drain selected scan.
    assert ledger.as_of().checkpoints == first.checkpoints
    assert deferred["deferred_sources"] == 1
    case.collect()
    assert drains == 3
    totals = rollup(item, ledger.as_of())
    assert totals.direct.tokens["output_tokens"] == 3
    assert totals.direct.observation_count == 1


def test_status_interruption_does_not_claim_new_observed_time_and_busy_keeps_heartbeat(
    collector_policy, monkeypatch
):
    import sqlite3
    from datetime import timedelta

    from test_codex import end

    case = collector_policy
    native = case.native
    case.configure()
    path = native.root / "codex.jsonl"
    native.write(path, _codex_transcript(native.checkout))
    first = case.collect()
    (old,) = first["sources"]
    assert old["observed_through"] is not None
    case.clock.now.return_value += timedelta(minutes=1)
    final_offset = native.write(path, [end()], append=True)

    def fail_publish(*args, **kwargs):
        raise OSError("synthetic status interruption")

    with monkeypatch.context() as patch:
        patch.setattr(service, "_publish", fail_publish)
        with pytest.raises(OSError, match="synthetic status interruption"):
            case.collect()
    status = case.status()
    (changed,) = status["sources"]
    assert status["heartbeat"] == first["heartbeat"]
    assert changed["offset"] == final_offset > old["offset"]
    assert changed["observed_through"] is None
    assert changed["lag_seconds"] is None

    def busy(self, *args):
        raise sqlite3.OperationalError("database is locked")

    with monkeypatch.context() as patch:
        patch.setattr(Ledger, "as_of", busy)
        status = case.status()
    assert status["read_gap"]
    assert status["heartbeat"] == first["heartbeat"]
    assert status["sources"] == []


def test_continuous_writer_acknowledges_binding_correction_and_anchor(
    project, monkeypatch
):
    import shlex
    from dataclasses import replace
    from decimal import Decimal

    import test_claude as claude
    import test_codex as codex

    from aitm_usage import service
    from aitm_usage.scopes import session_reference
    from aitm_usage.sources.claude import claude_request_boundary_reference
    from aitm_usage.sources.codex import codex_request_boundary_reference
    from aitm_usage.sources.scan import checkout_anchor_reference
    from aitm_usage.types import (
        BoundaryKind,
        DevelopmentBinding,
        ItemKey,
        ItemKind,
        ScopeCorrection,
        ScopeMarker,
        WorkPhase,
        encode_binding,
        encode_correction,
        encode_marker,
    )

    root, sources, checkout, config, command = project
    added = checkout.with_name("added-private-worktree")
    added.mkdir()
    command("register", "--config", str(config), "--json")
    ledger = Ledger.open(root, PROJECT)
    anchor_id, bind_id, mark_id, correct_id = (
        UUID(int=n) for n in (923, 924, 925, 926)
    )
    anchor = _json_file(
        root.parent,
        "anchor.json",
        {
            "command_id": str(anchor_id),
            "project_id": str(PROJECT),
            "checkout": str(added),
        },
    )
    child = ItemKey(ItemKind.ISSUE, 85)
    other = ItemKey(ItemKind.ISSUE, 86)
    cl_session = session_reference(ledger, Provider.CLAUDE, str(claude.SESSION))
    cx_session = session_reference(ledger, Provider.CODEX, str(codex.SESSION))
    mark = ScopeMarker(
        mark_id,
        Provider.CLAUDE,
        cl_session,
        1,
        BoundaryKind.REQUEST,
        claude_request_boundary_reference(ledger, cl_session, mark_id),
        claude.AFTER,
        child,
        WorkPhase.PLANNING,
        ledger.pseudonymize("participant", "cl"),
        PROJECT,
        receipt_ref=ledger.pseudonymize("scope-receipt", str(mark_id)),
    )
    bind_marker = ScopeMarker(
        bind_id,
        Provider.CODEX,
        cx_session,
        1,
        BoundaryKind.REQUEST,
        codex_request_boundary_reference(ledger, cx_session, bind_id),
        codex.AFTER,
        child,
        WorkPhase.DEVELOPMENT,
        ledger.pseudonymize("participant", "cx"),
        PROJECT,
        receipt_ref=ledger.pseudonymize("scope-receipt", str(bind_id)),
        attempt_ref=ledger.pseudonymize("attempt", "attempt-1"),
    )
    mark_path, binding_path, correction_path = (
        root.parent / name
        for name in ("marker.json", "binding.json", "correction.json")
    )
    mark_path.write_bytes(encode_marker(mark))
    binding_path.write_bytes(
        encode_binding(
            DevelopmentBinding(
                bind_marker, checkout_anchor_reference(ledger, checkout), 1
            )
        )
    )
    correction_path.write_bytes(
        encode_correction(
            ScopeCorrection(
                correct_id,
                PROJECT,
                replace(mark, item=other),
                ledger.pseudonymize("evidence", "repair"),
            )
        )
    )
    mark_args = (
        "scope",
        "mark",
        "--marker",
        str(mark_path),
        "--session-id",
        str(claude.SESSION),
        "--json",
    )
    bind_args = ("development", "bind", "--binding", str(binding_path), "--json")
    polls = 0
    monkeypatch.setenv("CODEX_THREAD_ID", str(codex.SESSION))

    def between_polls(interval):
        nonlocal polls
        assert interval == 15
        status = command("status", "--json")
        assert status["producer_mode"] == "service"
        assert status["producer_pid"] == os.getpid()
        polls += 1
        assert (
            command("collect-once", "--json", expected=1)["status"] == "writer-active"
        )
        if polls == 1:
            assert (
                command("source", "add-anchor", "--anchor", str(anchor), "--json")[
                    "status"
                ]
                == "queued"
            )
            for item in ("85", "86"):
                assert (
                    command(
                        "item", "parent", "--child", item, "--epic", "83", "--json"
                    )["status"]
                    == "queued"
                )
            marked = command(*mark_args)
            bound = command(*bind_args)
            assert marked["status"] == bound["status"] == "queued"
            (memo,) = (root / service.CLAUDE_SESSIONS_NAME).iterdir()
            assert memo.read_bytes() == json.dumps(cl_session.value).encode()
            shell = shlex.join(("aitm-usage", "--project", str(root), *mark_args))
            claude.write(
                sources / "claude.jsonl",
                [
                    claude.user(added),
                    *claude._native_tool_turn(added, shell, json.dumps(marked)),
                ],
            )
            first, last, total = (
                codex.usage(8, 2),
                codex.usage(9, 3),
                codex.usage(17, 5),
            )
            codex.write(
                sources / "codex.jsonl",
                [
                    codex.startup(checkout),
                    *codex.begin(checkout),
                    codex.event(
                        "thread_settings_applied",
                        thread_id=str(codex.SESSION),
                        thread_settings={
                            "model": "gpt-6-astra",
                            "model_provider_id": "openai",
                            "service_tier": "default",
                        },
                    ),
                    codex.tool_call(ledger, binding_path, bind=True),
                    codex.response("before-bind", first, first),
                    codex.tool_output(bind_id, stdout=json.dumps(bound)),
                    codex.counter(first, first),
                    codex.response("after-bind", total, last),
                    codex.counter(total, last),
                    codex.end(),
                ],
            )
        elif polls == 2:
            assert (
                command("source", "add-anchor", "--anchor", str(anchor), "--json")[
                    "status"
                ]
                == "accepted"
            )
            assert command(*bind_args)["status"] == "accepted"
            assert command(*mark_args)["status"] == "accepted"
            assert not ledger.as_of().checkpoints
        elif polls == 3:
            direct = command("rollup", "--item", "85", "--json")["direct"]
            assert direct["tokens"]["output_tokens"] == 7
            assert direct["observation_count"] == 2
            assert Decimal(direct["known_usd"]) > 0
            assert direct["unknown_price_count"] == 1
            assert (
                command(
                    "scope", "correct", "--correction", str(correction_path), "--json"
                )["status"]
                == "queued"
            )
        elif polls == 4:
            assert (
                command(
                    "scope", "correct", "--correction", str(correction_path), "--json"
                )["status"]
                == "accepted"
            )
            totals = command("rollup", "--item", "83", "--json")
            assert totals["direct"]["observation_count"] == 0
            assert totals["inclusive"]["observation_count"] == 2
            assert totals["inclusive"]["tokens"]["output_tokens"] == 7
            assert (
                command("rollup", "--item", "86", "--json")["direct"]["tokens"][
                    "output_tokens"
                ]
                == 4
            )
            raise KeyboardInterrupt

    monkeypatch.setattr(service.time, "sleep", between_polls)
    assert command("service", "run") == ""
    assert polls == 4
    for path in (root / "claude-sessions").iterdir():
        assert str(claude.SESSION).encode() not in path.read_bytes()

    denied_id = UUID(int=933)
    denied = checkout.with_name("uncommitted-anchor")
    denied.mkdir()
    proposal = _json_file(
        root.parent,
        "uncommitted-anchor.json",
        {
            "command_id": str(denied_id),
            "project_id": str(PROJECT),
            "checkout": str(denied),
        },
    )
    _assert_generic_anchor_cannot_replace_admission(
        ledger,
        command,
        ("source", "add-anchor", "--anchor", str(proposal), "--json"),
        denied_id,
        lambda: (path.name for path in (root / "source-anchors").iterdir()),
        lambda target: (root / "inbox" / target).exists(),
        "effect-first",
        monkeypatch,
    )


@pytest.mark.parametrize("account_provider", ["codex", "claude"])
def test_quota_authority_is_exact_stream_and_provider(
    collector_policy, account_provider
):
    from aitm_usage.scopes import session_reference

    case = collector_policy
    ledger, native = case.ledger, case.native
    for provider in ("codex", "claude"):
        data = (FIXTURES / provider / "usage.jsonl").read_bytes()
        native.contents[native.root / f"{provider}.jsonl"] = data.replace(
            b"CHECKOUT", str(native.checkout).encode()
        )
    session_ref = session_reference(ledger, Provider.CODEX, str(UUID(int=0x101)))
    stream = ledger.pseudonymize("codex-stream", session_ref.value)
    account = ledger.pseudonymize("account", "private-confirmed-account")
    case.configure(
        account_refs=(
            service._AccountAuthority(Provider(account_provider), stream, account),
        ),
        retention_limits=(service._RetentionLimit(Provider.CODEX, 604800),),
    )
    status = case.collect()
    expected = "observed" if account_provider == "codex" else "unknown"
    assert status["coverage"]["codex"]["quota"] == expected
    assert status["coverage"]["claude"]["quota"] == "unknown"
    assert status["task_quota"] == "unknown"
    assert status["coverage"]["codex"]["actual_spend"] == "unknown"
    assert {
        source["provider"]: source["retention_seconds"] for source in status["sources"]
    } == {
        "codex": 604800,
        "claude": None,
    }


@pytest.mark.parametrize("explicit", [False, True])
def test_unresolved_earlier_segment_holds_frontier_unless_positively_excluded(
    collector_policy, explicit
):
    from test_claude import request, usage, user

    from aitm_usage.sources.scan import discover, scan

    case = collector_policy
    native, ledger = case.native, case.ledger
    checkout = native.checkout
    unrelated = checkout.with_name("unrelated-private")
    native.write(
        native.root / "claude.jsonl",
        [
            user(unrelated),
            request(
                unrelated, req="outside-req", msg="outside-msg", counts=usage(output=50)
            ),
            user(checkout),
            request(
                checkout, req="inside-req", msg="inside-msg", counts=usage(output=4)
            ),
        ],
    )
    case.configure()
    if explicit:
        registration = service.load_registration(ledger)
        (candidate,) = discover(registration)
        batch = scan(candidate, None, registration.cutoff)
        case.configure(excluded_segments=(batch.frames[0].segment_ref,))
    status = case.collect()
    view = ledger.as_of()
    measured = [
        r.record.tokens.output_tokens
        for r in view.current
        if isinstance(r.record, UsageObservation)
    ]
    assert measured == ([4] if explicit else [])
    assert status["held_sources"] == (0 if explicit else 1)


def test_status_matches_producer_runtime_and_authenticates_observed_time(monkeypatch):
    def change_watermark(payload):
        payload["observed"][0]["through"] = "2026-11-09T16:01:00+00:00"

    first, status = _read_changed_status(monkeypatch, change_watermark)
    assert first["collector_version"] == "1.2.3"
    assert first["collector_interpreter_version"] == "3.13.9"
    ref = first["sources"][0]["source_ref"]
    source = next(source for source in status["sources"] if source["source_ref"] == ref)
    assert source["observed_through"] is None
    assert source["lag_seconds"] is None
    assert source["offset"] > 0


@pytest.mark.parametrize("owner_matches", [True, False])
def test_claude_quota_still_requires_native_same_segment_owner(
    collector_policy, owner_matches
):
    from datetime import timedelta

    from test_claude import ACCOUNT, AFTER, SESSION, owner, request, row, user

    from aitm_usage.scopes import session_reference
    from aitm_usage.types import AccountObservation

    case = collector_policy
    native, ledger = case.native, case.ledger
    checkout = native.checkout
    session_ref = session_reference(ledger, Provider.CLAUDE, str(SESSION))
    stream = ledger.pseudonymize("claude-stream", session_ref.value)
    account = ledger.pseudonymize(
        "claude-account", str(ACCOUNT if owner_matches else UUID(int=987))
    )
    native.write(
        native.root / "claude.jsonl",
        [
            user(checkout),
            request(checkout),
            owner(),
            row(
                "rate_limit_event",
                checkout,
                rate_limit_info={
                    "status": "allowed",
                    "rateLimitType": "seven_day",
                    "resetsAt": int((AFTER + timedelta(hours=1)).timestamp()),
                    "utilization": 0.2,
                },
            ),
        ],
    )
    case.configure(
        account_refs=(service._AccountAuthority(Provider.CLAUDE, stream, account),),
    )
    status = case.collect()
    assert status["coverage"]["claude"]["quota"] == (
        "observed" if owner_matches else "unknown"
    )
    assert status["task_quota"] == "unknown"
    quota = [
        r.record
        for r in ledger.as_of().current
        if isinstance(r.record, AccountObservation)
    ]
    if owner_matches:
        (reading,) = quota
        assert reading.account_ref == account
        assert reading.percent_milli == 20000
    else:
        assert not quota


def test_unstaged_typed_anchor_command_cannot_enroll(collector_policy, monkeypatch):
    from aitm_usage import scopes
    from aitm_usage.sources.scan import checkout_anchor_reference
    from aitm_usage.types import (
        CommandReceipt,
        InboxCommand,
        MarkerDisposition,
        ProjectRegistration,
        Revision,
        SourceAnchorCommand,
    )

    case = collector_policy
    ledger, native = case.ledger, case.native
    added = native.checkout.with_name("private-unstaged")
    native.checkout_paths.add(added)
    monkeypatch.setattr(
        service, "_directory_available", lambda path: path in {native.root, added}
    )
    native.write(native.root / "codex.jsonl", _codex_transcript(added))
    case.configure()
    before = ledger.as_of()
    (registration,) = [
        r.record for r in before.current if isinstance(r.record, ProjectRegistration)
    ]
    anchor_id = UUID(int=929)
    payload = SourceAnchorCommand(
        anchor_id,
        PROJECT,
        registration.configuration_ref,
        checkout_anchor_reference(ledger, added),
    )
    proposal = InboxCommand(anchor_id, PROJECT, payload)
    key = ledger.pseudonymize("inbox-command", str(anchor_id))
    pinned, inbox = object(), SimpleNamespace(fd=8)
    queued_bytes = {}

    def publish(directory, name, data):
        assert directory is inbox and name not in queued_bytes
        queued_bytes[name] = data
        return True

    def read_receipt(query, params):
        assert query.startswith("SELECT revision, payload FROM revisions WHERE key")
        assert params == (key.value,)
        receipt = next(
            (revision for revision in ledger.as_of().current if revision.key == key),
            None,
        )
        row = (
            None if receipt is None else (receipt.revision, _encode(receipt, Revision))
        )
        return SimpleNamespace(fetchone=lambda: row)

    monkeypatch.setattr(scopes, "_pin_directory", lambda _: nullcontext(pinned))
    monkeypatch.setattr(
        scopes, "_inbox_publication", lambda *a, **k: nullcontext((pinned, inbox))
    )
    monkeypatch.setattr(scopes, "_read_private", lambda _, name: queued_bytes.get(name))
    monkeypatch.setattr(scopes, "_publish", publish)
    monkeypatch.setattr(
        scopes,
        "_filesystem",
        SimpleNamespace(list_entries=lambda _: tuple(queued_bytes)),
    )
    monkeypatch.setattr(
        ledger_module.Ledger,
        "reader",
        lambda _: nullcontext(SimpleNamespace(execute=read_receipt)),
    )

    assert scopes.enqueue_command(ledger.root, proposal) is None
    (publication,) = scopes._read_publications(inbox, ledger).publications
    assert publication.command == proposal
    digest = ledger.validate_command(proposal)
    disposition, evidence, effects = scopes._evaluate(
        ledger, publication.command, before, (), {}
    )
    assert (disposition, evidence, effects) == (MarkerDisposition.CONFLICT, None, ())
    case.commit_revisions(
        Revision(key, 1, CommandReceipt(proposal, digest, disposition))
    )
    assert ledger.command_receipt(proposal).disposition is MarkerDisposition.CONFLICT
    case.collect()
    assert service.load_registration(ledger).checkout_anchors == (native.checkout,)
    checkpoints = ledger.as_of().checkpoints
    assert checkpoints and all(entry.cursor.offset == 0 for entry in checkpoints)
    assert not any(
        isinstance(r.record, UsageObservation) for r in ledger.as_of().current
    )


def test_exact_queued_anchor_retries_when_checkout_returns(anchor_policy):
    case = anchor_policy
    anchor_id = UUID(int=930)
    name = f"{anchor_id}.json"
    command, args = case.command, case.proposal(anchor_id)
    assert command(*args)["status"] == "queued"
    queued = case.files[case.inbox][name]
    case.native.checkout_paths.remove(case.added)
    command("collect-once", "--json")
    assert command(*args)["status"] == "pending"
    assert case.files[case.inbox][name] == queued
    checkpoints = case.ledger.as_of().checkpoints
    assert checkpoints and all(entry.cursor.offset == 0 for entry in checkpoints)
    case.native.checkout_paths.add(case.added)
    command("collect-once", "--json")
    assert command(*args)["status"] == "accepted"
    command("collect-once", "--json")
    assert case.ledger.as_of().checkpoints


def test_reused_locator_keeps_previous_checkpoint_and_reports_missing_stream(
    collector_policy,
):
    from test_codex import SESSION

    from aitm_usage.types import Diagnostic, DiagnosticCode

    case = collector_policy
    ledger, native = case.ledger, case.native
    case.configure()
    path = native.root / "codex.jsonl"
    native.write(path, _codex_transcript(native.checkout))
    initial = case.collect()
    before = ledger.as_of()
    assert len(before.checkpoints) == 1 and initial["missing_sources"] == 0
    (observed,) = (r for r in before.current if isinstance(r.record, UsageObservation))
    assert observed.record.tokens.output_tokens == 4
    native.contents[path] = native.contents[path].replace(
        str(SESSION).encode(), str(UUID(int=0x123)).encode()
    )
    status = case.collect()
    after = ledger.as_of()
    assert after.checkpoints == before.checkpoints
    assert [r for r in after.current if isinstance(r.record, UsageObservation)] == [
        observed
    ]
    assert status["missing_sources"] == 1
    assert any(
        isinstance(r.record, Diagnostic)
        and r.record.code is DiagnosticCode.SOURCE_REPLACED
        for r in after.current
    )


@pytest.mark.parametrize("layout", ["effect-first", "receipt-first", "same-commit"])
def test_generic_anchor_writes_cannot_replace_inbox_admission(
    anchor_policy, monkeypatch, layout
):
    case = anchor_policy
    anchor_id = UUID(int=933)

    def queue_contains(target):
        return target.name in case.files.get(case.inbox / target.parent, {})

    _assert_generic_anchor_cannot_replace_admission(
        case.ledger,
        case.command,
        case.proposal(anchor_id),
        anchor_id,
        lambda: case.files[case.anchors],
        queue_contains,
        layout,
        monkeypatch,
    )


def _assert_generic_anchor_cannot_replace_admission(
    ledger, command, args, anchor_id, anchor_files, queue_contains, layout, monkeypatch
):
    from aitm_usage import service
    from aitm_usage.ledger import LedgerError
    from aitm_usage.types import (
        CommandReceipt,
        Diagnostic,
        DiagnosticCode,
        LedgerBatch,
        MarkerDisposition,
        Revision,
        SourceAnchor,
    )

    previous_usage = tuple(
        row
        for row in ledger.as_of().current
        if isinstance(row.record, UsageObservation)
    )
    name = f"{anchor_id}.json"
    staged = service.stage_source_anchor(ledger, Path(args[3]))
    payload = staged.payload
    effect = Revision(
        ledger.pseudonymize("collector-source-anchor", str(anchor_id)),
        1,
        SourceAnchor(
            payload.command_id,
            payload.project_id,
            payload.configuration_ref,
            payload.anchor_ref,
        ),
    )
    receipt = CommandReceipt(
        staged, ledger.validate_command(staged), MarkerDisposition.ACCEPTED
    )
    if layout != "same-commit":
        # A genuine dispatcher decision is interrupted before commit. A
        # private route proof must not turn split writes into an atomic pair.
        assert command(*args)["status"] == "queued"

        def interrupted(*args, **kwargs):
            assert (
                len(
                    [
                        name
                        for name in anchor_files()
                        if name.startswith(f"{anchor_id}.")
                        and name.endswith(".attested")
                    ]
                )
                == 1
            )
            raise OSError("synthetic interruption before inbox commit")

        with monkeypatch.context() as patch:
            patch.setattr(Ledger, "commit_command", interrupted)
            command("collect-once", "--json", expected=1)
        if layout == "effect-first":
            ledger.apply(LedgerBatch((effect,)))
        effects = (
            Revision(
                ledger.pseudonymize("fixture", "unrelated-diagnostic"),
                1,
                Diagnostic(
                    DiagnosticCode.SOURCE_UNAVAILABLE, datetime.fromisoformat(CUTOFF)
                ),
            ),
        )
    else:
        # The two canonical revisions really share one commit here. No
        # collector inbox decision authorized that commit.
        effects = (effect,)
    with ledger.writer() as writer:
        writer.commit_command(
            receipt, effects, expected_sequence=writer.as_of().sequence
        )
        if layout == "receipt-first":
            writer.apply(LedgerBatch((effect,)))
    with pytest.raises(LedgerError):
        service.load_registration(ledger)
    assert command("collect-once", "--json", expected=1) == {
        "status": "collection-failed"
    }
    retry = command(*args, expected=1)
    assert retry.strip() == "aitm-usage: invalid private inbox command or project"
    if layout != "same-commit":
        assert queue_contains(Path(name))
    assert not queue_contains(Path("acks") / name)
    assert (
        tuple(
            row
            for row in ledger.as_of().current
            if isinstance(row.record, UsageObservation)
        )
        == previous_usage
    )


def test_anchor_route_retry_after_private_attestation_interruption(
    anchor_policy, monkeypatch
):
    from aitm_usage.types import Diagnostic, DiagnosticCode, LedgerBatch, Revision

    case = anchor_policy
    ledger, command, added = case.ledger, case.command, case.added
    checkout = case.native.checkout
    anchor_id = UUID(int=934)
    args = case.proposal(anchor_id)
    assert command(*args)["status"] == "queued"
    proofs = case.files[case.anchors]

    def attestations():
        return [
            name
            for name in proofs
            if name.startswith(f"{anchor_id}.") and name.endswith(".attested")
        ]

    def interrupted(*args, **kwargs):
        assert len(attestations()) == 1
        raise OSError("synthetic interruption after attestation")

    with monkeypatch.context() as patch:
        patch.setattr(Ledger, "commit_command", interrupted)
        command("collect-once", "--json", expected=1)
    assert service.load_registration(ledger).checkout_anchors == (checkout,)
    assert command(*args)["status"] == "queued"
    (orphan,) = attestations()
    original = proofs[orphan]

    # Retry after another legitimate commit moved the expected sequence.
    ledger.apply(
        LedgerBatch(
            (
                Revision(
                    ledger.pseudonymize("fixture", "intervening-diagnostic"),
                    1,
                    Diagnostic(
                        DiagnosticCode.SOURCE_UNAVAILABLE,
                        datetime.fromisoformat(CUTOFF),
                    ),
                ),
            )
        )
    )
    command("collect-once", "--json")
    assert command(*args)["status"] == "accepted"
    assert service.load_registration(ledger).checkout_anchors == tuple(
        sorted((checkout, added))
    )
    assert proofs[orphan] == original
    assert len(attestations()) == 2
    command("collect-once", "--json")
    assert any(isinstance(r.record, UsageObservation) for r in ledger.as_of().current)


def test_zero_held_frontier_pins_identity_before_source_replacement(collector_policy):
    case = collector_policy
    ledger, native = case.ledger, case.native
    case.configure()
    source = native.root / "codex.jsonl"
    unapproved = native.checkout.with_name("unbound-private")
    native.write(source, _codex_transcript(unapproved))
    case.collect()
    (checkpoint,) = ledger.as_of().checkpoints
    assert checkpoint.cursor.offset == checkpoint.provider.ordinal == 0
    assert checkpoint.provider.baseline is None
    assert checkpoint.provider.epoch_ref is None
    assert not any(
        isinstance(r.record, UsageObservation) for r in ledger.as_of().current
    )

    # The same locator now observes a second inode with eligible checkout bytes.
    old_identity = native.identities.pop(source)
    native.write(source, _codex_transcript(native.checkout))
    status = case.collect()
    assert native.identities[source] != old_identity
    view = ledger.as_of()
    assert view.checkpoints == (checkpoint,)
    assert not any(isinstance(r.record, UsageObservation) for r in view.current)
    assert status["coverage"]["codex"]["diagnostics"] > 0


@pytest.mark.parametrize("loss", ["after-interrupted-ack", "before-first-ack"])
def test_unproven_accepted_anchor_preserves_queue_until_proof_restored(
    anchor_policy, monkeypatch, loss
):
    from aitm_usage import scopes

    case = anchor_policy
    anchor_id = UUID(int=935)
    name = f"{anchor_id}.json"
    ledger, command = case.ledger, case.command
    args = case.proposal(anchor_id)
    assert command(*args)["status"] == "queued"
    attestations = case.files[case.anchors]
    queued = case.files[case.inbox]
    original_commit = Ledger.commit_command

    saved = {}

    def lose_proof():
        (proof,) = [key for key in attestations if key.endswith(".attested")]
        saved[proof] = attestations.pop(proof)

    def commit_without_proof(*args, **kwargs):
        receipt = original_commit(*args, **kwargs)
        lose_proof()
        return receipt

    def interrupt_ack(*args, **kwargs):
        raise OSError("synthetic interruption before acknowledgment")

    with monkeypatch.context() as patch:
        if loss == "after-interrupted-ack":
            patch.setattr(scopes, "_acknowledge", interrupt_ack)
        else:
            patch.setattr(Ledger, "commit_command", commit_without_proof)
        assert command("collect-once", "--json", expected=1) == {
            "status": "collection-failed"
        }
    if loss == "after-interrupted-ack":
        lose_proof()

    acks = case.files[case.acks]
    assert name in queued and name not in acks
    sequence = ledger.as_of().sequence
    assert command("collect-once", "--json", expected=1) == {
        "status": "collection-failed"
    }
    retry = command(*args, expected=1)
    assert retry.strip() == "aitm-usage: invalid private inbox command or project"
    status = command("status", "--json")
    assert status["registration_gap"] is True
    assert status["read_gap"] is False
    assert str(case.added) not in json.dumps(status)
    assert name in queued and name not in acks
    assert ledger.as_of().sequence == sequence
    assert not ledger.as_of().checkpoints

    attestations.update(saved)
    command("collect-once", "--json")
    assert command(*args)["status"] == "accepted"
    assert name in acks and name not in queued
    assert command("status", "--json")["registration_gap"] is False
    assert any(isinstance(r.record, UsageObservation) for r in ledger.as_of().current)


def test_one_shot_status_uses_collecting_subprocess_pid(
    project, pytestconfig, monkeypatch
):
    import subprocess

    root, sources, checkout, config, command = project
    _fixtures(sources, checkout, partial=True)
    with monkeypatch.context() as patch:
        patch.setattr(
            Ledger, "apply", Mock(side_effect=OSError("registration interrupted"))
        )
        command("register", "--config", str(config), "--json", expected=1)
    assert Ledger.open(root, PROJECT).as_of().sequence == 0
    assert (root / service.REGISTRATION_NAME).stat().st_mode & 0o777 == 0o600
    command("register", "--config", str(config), "--json")
    runner = FIXTURES / "service" / "run_cli.py"
    console = Path(sys.executable).with_name("aitm-usage")
    with subprocess.Popen(
        [
            sys.executable,
            str(runner),
            str(root.parent / "control"),
            str(console),
            "-",
            "-",
            "-",
            "--project",
            str(root),
            "collect-once",
            "--json",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as process:
        output, error = process.communicate(timeout=15)
        if os.environ.get("AITM_CI_CHILD_EVIDENCE") == "1":
            observer = pytestconfig.pluginmanager.get_plugin("pytest_evidence")
            assert observer is not None, (
                "CI child evidence requires the pytest observer"
            )
            observer.record_child(
                pytestconfig, "service-one-shot", process.pid, process.returncode
            )
        assert process.returncode == 0, error
        assert json.loads(output)["sequence"] > 0
        child_pid = process.pid
    status = command("status", "--json")
    assert status["producer_mode"] == "one-shot"
    assert status["producer_pid"] == child_pid
    assert status["producer_pid"] != os.getpid()
    assert len(status["sources"]) == 2
    for source in status["sources"]:
        path = sources / f"{source['provider']}.jsonl"
        assert source["offset"] == path.stat().st_size - len(b'{"private":"unfinished')

    sources.chmod(0o000)
    try:
        command("collect-once", "--json")
        unavailable = command("status", "--json")
    finally:
        sources.chmod(0o700)
    _assert_unavailable_root_watermarks(status, unavailable)

    stored = root / service.STATUS_NAME
    malformed = {**json.loads(stored.read_text()), "producer_pid": "123"}
    stored.write_text(json.dumps(malformed, separators=(",", ":"), sort_keys=True))
    _assert_malformed_service_status_keeps_watermarks(
        status, command("status", "--json")
    )


def test_legacy_status_keeps_heartbeat_and_authenticated_watermarks(monkeypatch):
    before, legacy = _status_with_private_input(monkeypatch, {})
    assert legacy["producer_mode"] is None
    assert legacy["producer_pid"] is None
    for key in (
        "heartbeat",
        "collector_version",
        "collector_interpreter_version",
        "sequence",
        "status_sequence",
        "read_gap",
        "registration_gap",
    ):
        assert legacy[key] == before[key]
    for previous, current in zip(before["sources"], legacy["sources"], strict=True):
        assert current["source_ref"] == previous["source_ref"]
        assert current["offset"] == previous["offset"]
        assert current["observed_through"] == previous["observed_through"]


def _read_changed_status(monkeypatch, mutate):
    ledger = _memory_ledger(ledger_module, PROJECT, b"h" * 32)
    when = datetime.fromisoformat(CUTOFF)
    config = service._Config(
        PROJECT, ("/fixture/transcripts",), ("/fixture/checkout",), when, (), (), ()
    )
    registration = service._registration_revision(ledger, config)

    def ref(value):
        return ledger.pseudonymize("fixture", value)

    checkpoint = SourceCheckpoint(
        SourceCursor(ref("stream"), ref("locator"), ref("file"), 1024, ref("prefix")),
        ProviderCheckpoint(Provider.CODEX, format_version=1),
    )
    view = LedgerView(PROJECT, 2, (registration,), (checkpoint,))
    committed = service._Status(
        PROJECT,
        registration.record.configuration_ref,
        when,
        "1.2.3",
        "3.13.9",
        service.CollectionReport(2, 0, 0, 0, 0, 0, False),
        (
            service._Observed(
                checkpoint.cursor.source_ref,
                service._observed_proof(ledger, checkpoint, when),
                when,
            ),
        ),
        service._ProducerMode.SERVICE,
        123,
    )
    pinned = object()
    files = {
        service.STATUS_NAME: _encode(committed, service._Status).encode(),
        service.REGISTRATION_NAME: _encode(config, service._Config).encode(),
    }

    def private_read(directory, name):
        assert directory is pinned
        return files[name]

    monkeypatch.setattr(Ledger, "as_of", lambda self: view)
    monkeypatch.setattr(service, "_pin_directory", lambda path: nullcontext(pinned))
    monkeypatch.setattr(service, "_read_private", private_read)
    monkeypatch.setattr(service, "version", lambda _: "1.2.3")
    before = service.status_report(ledger.root, ledger)
    assert before["sources"][0]["observed_through"] == CUTOFF
    assert before["producer_pid"] == 123
    payload = json.loads(files[service.STATUS_NAME])
    mutate(payload)
    files[service.STATUS_NAME] = json.dumps(
        payload, separators=(",", ":"), sort_keys=True
    ).encode()
    return before, service.status_report(ledger.root, ledger)


def _status_with_private_input(monkeypatch, invalid):
    def change_producer(payload):
        del payload["producer_mode"], payload["producer_pid"]
        payload.update(invalid)

    return _read_changed_status(monkeypatch, change_producer)


@pytest.mark.parametrize(
    "invalid",
    [
        {"producer_mode": "service"},
        {"producer_pid": 123},
        {"producer_mode": "service", "producer_pid": 0},
        {"producer_mode": "service", "producer_pid": True},
        {"producer_mode": "service", "producer_pid": "123"},
        {"producer_mode": "unexpected-private-mode", "producer_pid": 123},
    ],
)
def test_status_refuses_malformed_or_half_producer_witness(monkeypatch, invalid):
    before, status = _status_with_private_input(monkeypatch, invalid)
    assert status["producer_mode"] is None
    assert status["producer_pid"] is None
    assert status["heartbeat"] is None
    assert status["read_gap"] is False
    assert status["registration_gap"] is False
    assert [entry["offset"] for entry in status["sources"]] == [
        entry["offset"] for entry in before["sources"]
    ]
    assert all(entry["observed_through"] is None for entry in status["sources"])
    assert "unexpected-private-mode" not in json.dumps(status)
