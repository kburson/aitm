from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

import pytest

from aitm_core.delivery.dispatch_ledger import (
    DispatchHold,
    DispatchLedger,
    DispatchScope,
)


@pytest.fixture
def scope():
    return DispatchScope(
        store="store",
        project="project",
        story=1148,
        cycle="cycle",
        policy="1" * 64,
        core_workflow="2" * 64,
        attempt="native-attempt",
        generation=1,
        assignment="original-holder",
        repository_id=123,
        workflow_id=456,
        workflow_path=".github/workflows/delivery-pilot.yml",
        workflow_blob="a" * 40,
        workflow_sha256="3" * 64,
        actor_id=789,
        ref="refs/heads/pilot",
        commit="b" * 40,
        tree="c" * 40,
    )


def test_recovery_reopens_exact_nonce_without_disclosing_it_in_claim(tmp_path, scope):
    ledger = DispatchLedger(tmp_path)
    claim = ledger.prepare(scope)
    result = DispatchLedger(tmp_path).recover(claim)
    assert len(result) == 64 and int(result, 16) >= 0
    assert claim.commitment == sha256(bytes.fromhex(result)).hexdigest()
    assert result not in claim.model_dump_json()
    assert ledger.prepare(scope) == claim
    changed = scope.model_copy(update={"assignment": "unclaimed-holder"})
    assert changed.operation == scope.operation
    with pytest.raises(DispatchHold):
        ledger.prepare(changed)
    altered = claim.model_copy(update={"commitment": "0" * 64})
    with pytest.raises(DispatchHold):
        ledger.recover(altered)


def test_concurrent_preparations_share_one_original_commitment(tmp_path, scope):
    with ThreadPoolExecutor(max_workers=4) as pool:
        claims = list(
            pool.map(lambda _: DispatchLedger(tmp_path).prepare(scope), range(8))
        )
    assert all(claim == claims[0] for claim in claims)
    assert DispatchLedger(tmp_path).recover(claims[0])


def test_missing_or_unsafe_recovery_storage_does_not_regenerate(tmp_path, scope):
    home = tmp_path / "original"
    home.mkdir()
    claim = DispatchLedger(home).prepare(scope)
    replacement = tmp_path / "replacement"
    replacement.mkdir()
    with pytest.raises(DispatchHold):
        DispatchLedger(replacement).recover(claim)
    assert not list(replacement.iterdir())
    link = tmp_path / "link"
    link.symlink_to(home, target_is_directory=True)
    with pytest.raises(DispatchHold):
        DispatchLedger(link).recover(claim)
    ledger_dir = home / "hosted-dispatch"
    ledger_dir.chmod(0o755)
    with pytest.raises(DispatchHold):
        DispatchLedger(home).recover(claim)


def test_lost_dispatch_ack_keeps_sent_claim_and_second_process_only_recovers(
    tmp_path, scope
):
    from aitm_core.delivery.hosted_dispatch import (
        Dispatch,
        DispatchSnapshot,
        dispatch_once,
    )

    class SharedPlanning:
        snapshot = DispatchSnapshot("a" * 40)

        def read(self, operation):
            assert operation == scope.operation
            return self.snapshot

        def publish(self, expected, record):
            assert expected == self.snapshot
            self.snapshot = (
                DispatchSnapshot("b" * 40, record)
                if record.sent_at is None
                else DispatchSnapshot("c" * 40, record)
            )
            return self.snapshot

    attempts = []
    planning = SharedPlanning()

    def lose_response(bound, value):
        assert bound == scope and planning.snapshot.record.sent_at is not None
        assert DispatchLedger(tmp_path).recover(planning.snapshot.record.claim) == value
        attempts.append(value)
        raise TimeoutError("provider response lost")

    with pytest.raises(DispatchHold):
        dispatch_once(DispatchLedger(tmp_path), planning, scope, lose_response)
    assert len(attempts) == 1
    result = dispatch_once(DispatchLedger(tmp_path), planning, scope, lose_response)
    assert result == Dispatch(planning.snapshot.record, None)
    assert len(attempts) == 1
    assert DispatchLedger(tmp_path).recover(result.record.claim) == attempts[0]


def test_native_claim_refuses_stale_planning_head(tmp_path, scope, monkeypatch):
    from types import SimpleNamespace

    from aitm_core.delivery import dispatch_planning
    from aitm_core.delivery.hosted_dispatch import DispatchRecord, DispatchSnapshot

    claim = DispatchLedger(tmp_path).prepare(scope)
    view = SimpleNamespace(snapshot=SimpleNamespace(revision="f" * 40))
    monkeypatch.setattr(
        dispatch_planning.NativeDispatchPlanning, "_load", lambda self: view
    )
    store = dispatch_planning.NativeDispatchPlanning(None, scope)
    with pytest.raises(DispatchHold, match="changed"):
        store.publish(DispatchSnapshot("a" * 40), DispatchRecord(claim=claim))


def test_provider_acknowledgment_survives_cold_resume(tmp_path, scope):
    from aitm_core.delivery.hosted_dispatch import DispatchSnapshot, dispatch_once

    class SharedPlanning:
        snapshot = DispatchSnapshot("a" * 40)

        def read(self, operation):
            return self.snapshot

        def publish(self, expected, record):
            assert self.snapshot == expected
            revision = "b" if record.sent_at is None else "c"
            self.snapshot = DispatchSnapshot(revision * 40, record)
            return self.snapshot

    def once(_scope, _value):
        return 1234

    planning = SharedPlanning()
    first = dispatch_once(DispatchLedger(tmp_path), planning, scope, once)

    def never(_scope, _value):
        pytest.fail("acknowledged operations cannot dispatch again")

    recovered = dispatch_once(DispatchLedger(tmp_path), planning, scope, never)
    assert recovered == first
    assert recovered.acknowledged_run_id == 1234


def test_installed_dispatch_scope_uses_shared_core_and_keeps_nonce_private(
    tmp_path, scope, monkeypatch
):
    from types import SimpleNamespace

    from aitm_core.delivery import dispatch_planning
    from aitm_core.delivery.hosted_dispatch import DispatchSnapshot

    class MemoryPlanning:
        def __init__(self, authority, selected):
            assert authority is not None and selected == scope
            self.snapshot = DispatchSnapshot("a" * 40)

        def read(self, operation):
            assert operation == scope.operation
            return self.snapshot

        def publish(self, expected, record):
            assert self.snapshot == expected
            self.snapshot = DispatchSnapshot(
                ("c" if record.send_id else "b") * 40, record
            )
            return self.snapshot

    install = SimpleNamespace(repository=object())
    monkeypatch.setattr(dispatch_planning, "NativeDispatchPlanning", MemoryPlanning)
    monkeypatch.setattr(
        dispatch_planning, "state_directory", lambda repository: tmp_path, raising=False
    )

    def send(bound, nonce):
        assert bound == scope and len(nonce) == 64
        return 123

    authority = SimpleNamespace(workspace=SimpleNamespace(installation=install))
    result = dispatch_planning.dispatch_installed(authority, scope, send)
    assert result.acknowledged_run_id == 123
    assert "nonce" not in result.record.model_dump_json()


def test_dispatch_matches_pre_pickup_enrollment_across_assignment(scope):
    from aitm_core.delivery.hosted_enrollment import HostedEnrollment

    enroll = HostedEnrollment(
        store=scope.store,
        project=scope.project,
        story=scope.story,
        cycle=scope.cycle,
        planning_commit="d" * 40,
        policy=scope.policy,
        core_workflow=scope.core_workflow,
        repository_id=scope.repository_id,
        workflow_id=scope.workflow_id,
        workflow_path=scope.workflow_path,
        workflow_blob=scope.workflow_blob,
        workflow_sha256=scope.workflow_sha256,
        actor_id=scope.actor_id,
    )
    assert enroll.operation == scope.operation
    assert enroll.matches(
        scope.model_copy(update={"generation": 2, "assignment": "next"})
    )
    assert not enroll.matches(scope.model_copy(update={"workflow_blob": "0" * 40}))
    assert not enroll.matches(scope.model_copy(update={"cycle": "other"}))


def test_sent_dispatch_without_native_operation_record_is_refused(scope):
    from types import SimpleNamespace

    from aitm_core.delivery.dispatch_ledger import DispatchClaim
    from aitm_core.delivery.dispatch_planning import verify_dispatch_origin
    from aitm_core.delivery.hosted_dispatch import DispatchRecord

    sent = DispatchRecord(
        claim=DispatchClaim(scope=scope, commitment="a" * 64),
        sent_at="2026-12-11T00:00:00+00:00",
        send_id="pilot-dispatch",
    )
    repo = SimpleNamespace(read_blobs=lambda tree, paths: dict.fromkeys(paths))
    with pytest.raises(DispatchHold, match="registered"):
        verify_dispatch_origin(repo, SimpleNamespace(tree="b" * 40), sent)


def test_producer_registry_rejects_file_replacement(tmp_path, scope):
    ledger = DispatchLedger(tmp_path)
    with pytest.raises(DispatchHold, match="unavailable"):
        ledger.producer_database(scope.operation)
    path = ledger.producer_database(scope.operation, create=True)
    assert DispatchLedger(tmp_path).producer_database(scope.operation) == path
    path.rename(path.with_suffix(".original"))
    path.touch(mode=0o600)
    with pytest.raises(DispatchHold, match="replaced"):
        DispatchLedger(tmp_path).producer_database(scope.operation)


def test_hosted_enrollment_paths_only_select_the_active_native_cycle(scope):
    from types import SimpleNamespace

    from aitm_core.delivery.hosted_enrollment import (
        HostedEnrollment,
        scoped_hosted_enrollment_paths,
    )

    coordinates = set(HostedEnrollment.model_fields) - {
        "planning_commit",
        "cycle_first_sequence",
    }
    initial = HostedEnrollment(
        **scope.model_dump(include=coordinates),
        planning_commit="d" * 40,
    )
    reopened = initial.model_copy(
        update={"cycle": "new-cycle", "cycle_first_sequence": 54}
    )
    blobs = {value.path: value.content for value in (initial, reopened)}
    repo = SimpleNamespace(
        scoped_tree_path_names=lambda *_: tuple(blobs),
        read_blobs=lambda *_: blobs,
        has_regular_blob=lambda *_: True,
    )
    args = repo, "tree", scope.story
    assert scoped_hosted_enrollment_paths(*args, 1) == (initial.path,)
    assert scoped_hosted_enrollment_paths(*args, 54) == (reopened.path,)
    assert scoped_hosted_enrollment_paths(*args, 99) == ()


def test_dispatch_refuses_enrollment_from_prior_native_cycle(scope, monkeypatch):
    from types import SimpleNamespace as NS

    from aitm_core.delivery import dispatch_planning
    from aitm_core.delivery.hosted_enrollment import HostedEnrollment

    coordinates = set(HostedEnrollment.model_fields) - {
        "planning_commit",
        "cycle_first_sequence",
    }
    prior = HostedEnrollment(
        **scope.model_dump(include=coordinates), planning_commit="d" * 40
    )
    install = NS(store=NS(store_uuid=scope.store))
    authority = NS(workspace=NS(installation=install))
    view = NS(
        publication="verified",
        story=scope.story,
        policy=NS(
            source=NS(digest=scope.policy), workflow=NS(digest=scope.core_workflow)
        ),
        attempt=NS(started=NS(attempt=scope.attempt)),
        binding=NS(
            branch=scope.ref, generation=scope.generation, identity=scope.assignment
        ),
        repo=NS(read_blobs=lambda *_: {prior.path: prior.content}),
        snapshot=NS(tree="current"),
        raw=b"",
    )
    monkeypatch.setattr(dispatch_planning, "_load", lambda _: view)
    monkeypatch.setattr(dispatch_planning, "cycle_first_sequence", lambda _: 52)
    monkeypatch.setattr(
        dispatch_planning,
        "verify_enrollment_origin",
        lambda *_: pytest.fail("Historical enrollment reached the provider gate"),
    )
    with pytest.raises(DispatchHold, match="disagrees with the dispatch scope"):
        dispatch_planning.NativeDispatchPlanning(authority, scope).read(scope.operation)


@pytest.mark.parametrize("producer", [False, True], ids=["dispatch", "capture"])
@pytest.mark.parametrize(
    ("suffix", "observations", "hold"),
    [
        ("-journal", ("zero", FileNotFoundError), False),
        ("-journal", ("zero", "valid"), False),
        ("-journal", ("zero", "zero"), True),
        ("-journal", ("zero", "linked"), True),
        ("-journal", ("zero", "symlink"), True),
        ("-journal", ("zero", "foreign"), True),
        ("-journal", ("zero", "public"), True),
        ("-journal", ("zero", PermissionError), True),
        ("-journal", ("unsafe_zero",), True),
        ("-journal", ("linked",), True),
        ("-wal", ("zero",), True),
        ("-shm", ("zero",), True),
        ("", ("zero",), True),
    ],
)
def test_only_disappearing_rollback_journal_gets_one_recheck(
    tmp_path, scope, monkeypatch, producer, suffix, observations, hold
):
    import os
    import stat
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import Mock

    ledger = DispatchLedger(tmp_path)
    capture = ledger.producer_database(scope.operation, create=True)
    database = capture if producer else capture.with_name("dispatch.sqlite3")
    target = database.with_name(database.name + suffix)
    real_lstat = Path.lstat

    def file(links=1, mode=stat.S_IFREG | 0o600, owner=os.getuid()):
        return SimpleNamespace(st_nlink=links, st_mode=mode, st_uid=owner)

    states = {
        "valid": file(),
        "zero": file(0),
        "linked": file(2),
        "symlink": file(mode=stat.S_IFLNK | 0o600),
        "foreign": file(owner=os.getuid() + 1),
        "public": file(mode=stat.S_IFREG | 0o644),
        "unsafe_zero": file(0, stat.S_IFREG | 0o644),
    }
    inspect = Mock(side_effect=[states.get(item, item) for item in observations])

    def lstat(path):
        return inspect() if path == target else real_lstat(path)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "lstat", lstat)
        if hold:
            with pytest.raises(DispatchHold):
                ledger.producer_database(scope.operation)
        else:
            assert ledger.producer_database(scope.operation) == capture
    assert inspect.call_count == len(observations)
