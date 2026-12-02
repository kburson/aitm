import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from aitm_core.graduation import GraduationService
from aitm_core.machine.actions import ActionAdapter, ActionRequest
from aitm_core.models.common import LocalOutcome
from aitm_core.models.evidence import ActionFailed, ActionScope
from aitm_core.models.lifecycle import LifecycleState, WorkflowObservation
from aitm_core.providers.backlog import GraduationIntent, IssueRef
from aitm_core.services import ServicePorts
from aitm_core.store.objects import UnknownTree
from aitm_core.store.publication import Publisher
from aitm_core.store.validation import DiagnosedHistory, ValidationReport
from tests.support.c07 import PLANNING, installation
from tests.support.pickup import no_processes as no_processes
from tests.support.shared_store import SharedStoreFixture, run_schedule


def test_shared_fixture(tmp_path, no_processes):
    evidence = tmp_path / "failure.json"
    with pytest.raises(AssertionError, match="retain this trace"):
        with SharedStoreFixture.create(tmp_path, evidence) as fixture:
            left, right = fixture.clones
            assert left.identity != right.identity
            base = left.tip()
            assert right.tip().revision == base.revision
            installed = installation(left, base.revision)
            installed = replace(
                installed,
                store=installed.store.model_copy(update={"planning_remote": "origin"}),
            )
            publisher = Publisher(installed)
            candidate = left.create_commit(
                base, {".aitm/fixture.txt": b"publication\n"}, "fixture publication"
            ).revision
            barrier = fixture.barrier("before-push")

            def lose_ack():
                raise RuntimeError("publication ACK lost")

            def publish():
                barrier.pause()
                with fixture.faults.publication_ack(publisher, lose_ack):
                    with pytest.raises(RuntimeError, match="publication ACK lost"):
                        publisher._push(candidate, base.revision)

            with ThreadPoolExecutor(max_workers=1) as executor:
                worker = executor.submit(publish)
                try:
                    barrier.wait_until_paused()
                    assert not worker.done()
                    assert (
                        fixture.git(fixture.remote, "rev-parse", PLANNING)
                        == base.revision
                    )
                finally:
                    barrier.release()
                worker.result(timeout=5)

            def observe():
                fixture.git(right.root, "fetch", "origin")
                return fixture.git(right.root, "rev-parse", "FETCH_HEAD")

            assert fixture.git(fixture.remote, "rev-parse", PLANNING) == candidate
            assert right.tip().revision == base.revision
            with pytest.raises(UnknownTree):
                right.read_tree(candidate)
            assert observe() == candidate
            steps = (
                ("remote", lambda: fixture.git(fixture.remote, "rev-parse", PLANNING)),
                ("unadvanced-clone", lambda: right.tip().revision),
                ("published", lambda: right.read_tree(candidate).revision),
            )
            trace = run_schedule(71, steps)
            assert [item.name for item in trace.operations] != [
                name for name, _ in steps
            ]
            assert trace == run_schedule(71, steps)
            assert trace.commands
            assert {item.name: item.result for item in trace.operations} == {
                "remote": candidate,
                "published": candidate,
                "unadvanced-clone": base.revision,
            }

            original = GraduationService.build

            def stop_allocation(_service, _intent, proposal):
                assert proposal == IssueRef(number=1, issuer=installed.issuer)
                raise RuntimeError("allocation interrupted")

            intent = GraduationIntent(
                operation_id="fixture-allocation",
                source_kind="draft",
                source_id="fixture-draft",
                source_digest="1" * 64,
                issuer=installed.issuer,
                shared=True,
            )
            service = GraduationService(installed, None)
            with fixture.faults.allocation(stop_allocation):
                with pytest.raises(RuntimeError, match="allocation interrupted"):
                    service.build(intent, IssueRef(number=1, issuer=installed.issuer))
            assert GraduationService.build is original

            workflow = WorkflowObservation(
                workflow_id="fixture", revision="0" * 64, state_id="plan", label="Plan"
            )
            scope = ActionScope(
                origin_operation="fixture-action",
                owner="fixture",
                owner_version="1",
                action_id="fixture.example",
                target_version=1,
                attempt=None,
                workflow=workflow,
            )
            stale = ActionFailed(
                **scope.model_dump(), outcome="failed", proof_refs=("stale",)
            )
            action = ActionAdapter(
                "fixture",
                "1",
                "fixture.example",
                1,
                "fenced",
                lambda request: request.previous,
            )
            request = ActionRequest(
                1, scope, base, LifecycleState.model_construct(), None
            )
            adapter = fixture.faults.stale_action(
                action, lambda observed: stale if observed is request else None
            )
            assert adapter.reconcile(request) is stale

            report = ValidationReport(LocalOutcome.REFUSED, candidate, "injected")
            diagnosis = DiagnosedHistory(
                base, candidate, right.read_tree(candidate), "invalid"
            )
            ports = fixture.faults.repair(ServicePorts(), lambda *_args: report)
            assert (
                ports.forward_repair_verifier(installed.store, diagnosis, base)
                == report
            )

            def fail():
                raise AssertionError("retain this trace")

            run_schedule(1, (("cleanup-proof", fail),))

    assert not left.root.exists()
    assert not fixture.remote.exists()
    retained = json.loads(evidence.read_text())
    assert retained["failure"] == "AssertionError: retain this trace"
    assert retained["faults"] == [
        "publication_ack",
        "allocation",
        "stale_action",
        "repair",
    ]
    assert any(
        item["argv"][-5:]
        == [
            "--porcelain",
            f"--force-with-lease={PLANNING}:{base.revision}",
            "--",
            str(fixture.remote),
            f"{candidate}:{PLANNING}",
        ]
        and item["status"] == 0
        for item in retained["commands"]
    )
    assert retained["schedules"][0]["seed"] == 71
    assert len(retained["schedules"][0]["operations"]) == 3
    (failed,) = retained["schedules"][-1]["operations"]
    assert failed == {
        "name": "cleanup-proof",
        "result": None,
        "failure": retained["failure"],
    }
