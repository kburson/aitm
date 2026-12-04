"""Exercise deferred native evidence without a runner or GitHub credentials."""

import hashlib
from datetime import UTC, datetime
from io import BytesIO
from zipfile import ZipFile

import pytest

from tools.ci import native_validation as native

LAND = "8c8dd31e391f073407c46b5ba540c91cdadc90f3"
TESTED = "4ecdc3de89e6bd3513c6f03508ea1abcca3490e3"
RUN = 47279600684
REQUEST = {
    "id": "878/881/2026-12-04T23:41Z",
    "story": 878,
    "pr": 881,
    "landed": LAND,
    "registered_at": "2026-12-04T05:45:50Z",
    "slot": "2026-12-04T23:41:00Z",
    "owner": "kburson",
    "checks": [
        "darwin-filesystem",
        "windows-wheel",
        "windows-ntfs",
        "windows-observer",
    ],
}


def test_registration_is_retryable_and_preserves_original(tmp_path):
    store = native.Ledger(tmp_path)
    assert store.register(REQUEST) == store.register(REQUEST)
    with pytest.raises(ValueError, match="conflict"):
        store.register(REQUEST | {"owner": "other"})
    assert store.requests() == [REQUEST]


def test_historical_qualification_attempt_does_not_fulfill_routine_batch():
    jobs = [
        {"name": "macos", "conclusion": "skipped", "steps": []},
        {
            "name": "windows / Windows wheel and canonical bytes",
            "conclusion": "success",
            "steps": [
                {"name": name, "conclusion": conclusion}
                for name, conclusion in (
                    ("Verify the installed command and exact output bytes", "success"),
                    ("Verify canonical installed wheel output", "skipped"),
                    ("Qualify native NTFS with the installed wheel", "skipped"),
                    (
                        "Calibrate the owned process observer and measure the same NTFS contract",
                        "success",
                    ),
                )
            ],
        },
    ]

    def report(selector):
        assert selector == "windows-observer"
        return {"state": "success"}

    observed = native.inspect_jobs(jobs, REQUEST["checks"], report)
    assert observed == {
        "darwin-filesystem": {"state": "pending"},
        "windows-wheel": {"state": "pending"},
        "windows-ntfs": {"state": "pending"},
        "windows-observer": {"state": "success"},
    }


def test_hold_survives_nondecisive_attempt_and_clears_on_proven_repair(tmp_path):
    store = native.Ledger(tmp_path)
    store.register(REQUEST)
    failure = {"state": "failure", "tests": ["test_fs::test_watch"]}
    success = {"state": "success", "tests": ["test_fs::test_watch"]}
    now = datetime(2026, 12, 5, tzinfo=UTC)

    def record(run, source, check, repair=None):
        store.observe(
            REQUEST,
            {
                "run": run,
                "attempt": 1,
                "tested": source,
                "observed_at": "2026-12-05T00:00:00Z",
                "checks": {"darwin-filesystem": check},
            },
            repair=repair,
            ancestor=lambda base, head: (
                base == head or (base, head) == (LAND, TESTED) or head == "b" * 40
            ),
        )

    record(RUN, TESTED, failure)
    record(RUN + 1, TESTED, {"state": "infrastructure"})
    record(RUN + 2, "b" * 40, success)
    report = store.status(now)
    assert report["hold"][0]["source"] == TESTED
    assert report["hold"][0]["stories"] == [878]
    assert not native.admitted(report, "ordinary")
    assert native.admitted(report, "repair")

    record(RUN + 3, "b" * 40, success, repair="b" * 40)
    assert native.admitted(store.status(now), "ordinary")
    assert len(store.observations()) == 4


@pytest.mark.parametrize(
    ("xml", "result"),
    [
        (
            (
                '<testcase classname="fs" name="watch"><failure /></testcase>'
                '<testcase classname="fs" name="setup"><error /></testcase>'
            ),
            {"state": "failure", "tests": ["fs::watch"]},
        ),
        (
            '<testcase classname="fs" name="watch" />',
            {"state": "success", "tests": ["fs::watch"]},
        ),
        ('<testcase classname="fs" name="watch"><error /></testcase>', None),
        ('<testcase classname="fs" name="watch"><skipped /></testcase>', None),
        (
            (
                '<testcase classname="fs" name="watch" />'
                '<testcase classname="fs" name="other"><skipped /></testcase>'
            ),
            None,
        ),
    ],
    ids=["confirmed-failure", "pass", "test-error", "all-skipped", "partial-skip"],
)
def test_report_distinguishes_assertion_failure_from_infrastructure(xml, result):
    assert native.pytest_result(f"<testsuite>{xml}</testsuite>".encode()) == result


def test_unrelated_source_does_not_write_an_observation(tmp_path):
    store = native.Ledger(tmp_path)
    store.register(REQUEST)
    with pytest.raises(ValueError, match="does not descend"):
        store.observe(REQUEST, {"tested": TESTED}, ancestor=lambda *_: False)
    assert store.observations() == []


def test_run_ref_mismatch_and_cancelled_attempt_never_read_test_reports():
    class FakeReads:
        def attempt(self, attempt):
            assert (attempt.run, attempt.number) == (RUN, 1)
            return {
                "head_sha": TESTED,
                "workflow_id": native.WORKFLOW_ID,
                "path": native.WORKFLOW,
                "head_branch": self.branch,
                "event": "workflow_dispatch",
                "repository": {"id": native.REPOSITORY_ID},
                "head_repository": {"id": native.REPOSITORY_ID},
                "created_at": "2026-12-04T06:13:02Z",
                "updated_at": "2026-12-04T06:27:02Z",
                "status": "completed",
                "conclusion": "cancelled",
            }

    class Transport:
        def rest(self, route):
            assert route == "git/ref/heads/trunk"
            return f'{{"object":{{"sha":"{TESTED}"}}}}'.encode()

    fake = FakeReads()
    sweep = native.Sweep(Transport())
    sweep.reads = fake
    sweep.ancestor = lambda base, head: base == head
    fake.branch = "other"
    with pytest.raises(ValueError, match="unrelated"):
        sweep.inspect(REQUEST, native.Attempt(RUN, 1))
    fake.branch = "trunk"
    observation = sweep.inspect(REQUEST, native.Attempt(RUN, 1))
    assert observation["checks"] == {
        selector: {"state": "pending"} for selector in REQUEST["checks"]
    }


def test_repair_requires_the_previously_failing_test_to_pass():
    failure = {
        "check": "darwin-filesystem",
        "tests": ["fs::watch"],
        "source": LAND,
    }
    observation = {
        "checks": {"darwin-filesystem": {"state": "success", "tests": ["fs::other"]}}
    }
    assert not native.repairs(failure, observation, TESTED, lambda *_: True)


def test_only_digest_bound_exact_attempt_report_can_establish_failure():
    archive = BytesIO()
    with ZipFile(archive, "w") as zipfile:
        zipfile.writestr(
            "native-macos.xml",
            '<testsuite><testcase classname="fs" name="watch">'
            "<failure/></testcase></testsuite>",
        )
    body = archive.getvalue()
    digest = "sha256:" + hashlib.sha256(body).hexdigest()
    artifact = {
        "id": 9,
        "name": f"native-macos-{TESTED}-a1",
        "expired": False,
        "size_in_bytes": len(body),
        "digest": digest,
        "workflow_run": {
            "id": RUN,
            "repository_id": native.REPOSITORY_ID,
            "head_repository_id": native.REPOSITORY_ID,
            "head_sha": TESTED,
        },
    }

    class Transport:
        def rest_pages(self, route, *, repository_id):
            assert (
                route
                == f"actions/runs/{RUN}/artifacts?name={artifact['name']}&per_page=100"
            )
            assert repository_id == native.REPOSITORY_ID
            return ({"artifacts": [artifact]},)

        def rest(self, route, *, max_body):
            assert route == "actions/artifacts/9/zip"
            assert max_body == len(body)
            return self.body

    transport = Transport()
    transport.body = body
    sweep = native.Sweep(transport)
    attempt = native.Attempt(RUN, 1)
    assert sweep.artifact_report(attempt, TESTED, "darwin-filesystem") == {
        "state": "failure",
        "tests": ["fs::watch"],
        "artifact": 9,
        "digest": digest,
    }
    transport.body = b"x" * len(body)
    with pytest.raises(ValueError, match="digest or size"):
        sweep.artifact_report(attempt, TESTED, "darwin-filesystem")


def test_admission_rejects_orphaned_observation(tmp_path):
    store = native.Ledger(tmp_path)
    receipt = store.register(REQUEST)
    (receipt.parent / "run-1-1-wrong.json").write_bytes(
        native.canonical(
            {
                "story": 957,
                "request": "no-such-request",
                "run": 1,
                "attempt": 1,
                "tested": TESTED,
                "observed_at": "2026-12-05T00:00:00Z",
                "checks": {},
                "clears": [],
            }
        )
    )
    with pytest.raises(ValueError, match="does not match"):
        store.status(datetime(2026, 12, 5, tzinfo=UTC))


def test_repair_replay_requires_identical_verified_evidence(tmp_path):
    store = native.Ledger(tmp_path)
    store.register(REQUEST)
    test = "fs::watch"
    repair = "b" * 40
    failure = {
        "run": RUN,
        "attempt": 1,
        "tested": TESTED,
        "observed_at": "2026-12-04T10:00:00Z",
        "checks": {"darwin-filesystem": {"state": "failure", "tests": [test]}},
    }
    verified = failure | {
        "run": RUN + 1,
        "tested": repair,
        "observed_at": "2026-12-04T11:00:00Z",
        "checks": {"darwin-filesystem": {"state": "success", "tests": [test]}},
    }
    store.observe(REQUEST, failure, ancestor=lambda *_: True)
    first = store.observe(REQUEST, verified, ancestor=lambda *_: True, repair=repair)
    replay = store.observe(REQUEST, verified, ancestor=lambda *_: True, repair=repair)
    assert first == replay
    unverified = verified | {"checks": {"darwin-filesystem": {"state": "pending"}}}
    with pytest.raises(ValueError, match="does not verify"):
        store.observe(REQUEST, unverified, ancestor=lambda *_: True, repair=repair)


def test_refresh_discovers_new_completed_attempt_before_admission(tmp_path):
    store = native.Ledger(tmp_path)
    store.register(REQUEST)

    class Sweep:
        def recent(self, earliest):
            assert earliest == REQUEST["registered_at"]
            return [(native.Attempt(RUN, 1), TESTED, "2026-12-04T06:13:02Z")]

        def ancestor(self, base, head):
            return (base, head) == (LAND, TESTED)

        def inspect(self, request, attempt):
            assert request == REQUEST
            return {
                "run": attempt.run,
                "attempt": attempt.number,
                "tested": TESTED,
                "observed_at": "2026-12-04T06:27:02Z",
                "checks": {
                    selector: {"state": "failure", "tests": ["fs::watch"]}
                    for selector in request["checks"]
                },
            }

    assert native.refresh(store, Sweep()) == []
    assert len(store.observations()) == 1
    assert not native.admitted(
        store.status(datetime(2026, 12, 5, tzinfo=UTC)), "ordinary"
    )
    assert native.refresh(store, Sweep()) == []
    assert len(store.observations()) == 1


def test_failed_checkout_surfaces_infrastructure_even_if_test_was_skipped():
    jobs = [
        {
            "name": native.MAC_JOB,
            "conclusion": "failure",
            "steps": [
                {"name": "Checkout", "conclusion": "failure"},
                {
                    "name": native.CHECKS["darwin-filesystem"][1],
                    "conclusion": "skipped",
                },
            ],
        }
    ]
    assert native.inspect_jobs(jobs, ["darwin-filesystem"], lambda _: None) == {
        "darwin-filesystem": {"state": "infrastructure"}
    }


def test_observed_windows_assertion_failure_is_distinct_from_calibration_failure():
    artifact = {
        "schema": "aitm.windows-git-processes/v1",
        "source": {"commit": TESTED},
        "status": "unqualified",
    }
    assert native.windows_observer_result(native.canonical(artifact), TESTED) is None
    failure = {"state": "failure", "tests": ["ntfs::test_installed"]}
    artifact["ntfs_tests"] = failure
    assert native.windows_observer_result(native.canonical(artifact), TESTED) == failure
    assert native.windows_observer_result(native.canonical(artifact), LAND) is None


def test_refresh_discovers_prior_attempts_when_a_retry_is_still_queued():
    class Transport:
        def rest_pages(self, endpoint, *, repository_id):
            assert endpoint.startswith(f"actions/workflows/{native.WORKFLOW_ID}/runs?")
            assert repository_id == native.REPOSITORY_ID
            return (
                {
                    "total_count": 1,
                    "workflow_runs": [
                        {
                            "id": RUN,
                            "run_attempt": 2,
                            "head_sha": TESTED,
                            "created_at": "2026-12-04T06:13:02Z",
                            "status": "queued",
                        }
                    ],
                },
            )

    run_info = native.Sweep(Transport()).recent(REQUEST["registered_at"])
    assert run_info == [(native.Attempt(RUN, 1), TESTED, "2026-12-04T06:13:02Z")]


def test_unavailable_windows_report_preserves_verified_darwin_failure():
    jobs = [
        {
            "name": native.CHECKS[selector][0],
            "conclusion": conclusion,
            "steps": [{"name": native.CHECKS[selector][1], "conclusion": conclusion}],
        }
        for selector, conclusion in [
            ("darwin-filesystem", "failure"),
            ("windows-wheel", "success"),
        ]
    ]

    def report(selector):
        if selector == "windows-wheel":
            raise ValueError("unavailable archive")
        return {"state": "failure", "tests": ["fs::watch"]}

    assert native.inspect_jobs(
        jobs, ["darwin-filesystem", "windows-wheel"], report
    ) == {
        "darwin-filesystem": {"state": "failure", "tests": ["fs::watch"]},
        "windows-wheel": {"state": "infrastructure", "reason": "unavailable archive"},
    }


def test_prior_pass_does_not_hide_new_infrastructure_triage(tmp_path):
    store = native.Ledger(tmp_path)
    request = REQUEST | {"checks": ["darwin-filesystem"]}
    store.register(request)
    assessed = {
        "run": RUN,
        "attempt": 1,
        "tested": TESTED,
        "observed_at": "2026-12-04T06:27:02Z",
        "checks": {"darwin-filesystem": {"state": "success", "tests": ["fs::watch"]}},
    }
    store.observe(request, assessed, ancestor=lambda *_: True)
    later = assessed | {
        "run": RUN + 1,
        "observed_at": "2026-12-04T08:00:00Z",
        "checks": {
            "darwin-filesystem": {
                "state": "infrastructure",
                "reason": "runner unavailable",
            }
        },
    }
    store.observe(request, later, ancestor=lambda *_: True)
    status = store.status(datetime(2026, 12, 5, tzinfo=UTC))
    assert status["queue"] == []
    assert status["infrastructure"] == [
        {
            "story": 878,
            "request": REQUEST["id"],
            "owner": "kburson",
            "check": "darwin-filesystem",
            "run": RUN + 1,
            "attempt": 1,
            "source": TESTED,
            "reason": "runner unavailable",
        },
    ]
    assert native.admitted(status, "ordinary")


def test_pytest_call_failure_remains_verified_when_teardown_also_errors():
    xml = (
        b'<testsuite><testcase classname="fs" name="watch">'
        b"<failure/><error/></testcase></testsuite>"
    )
    assert native.pytest_result(xml) == {"state": "failure", "tests": ["fs::watch"]}


def test_admit_flags_unavailable_history_without_fabricating_a_native_hold(
    tmp_path, monkeypatch, capsys
):
    ledger = native.Ledger(tmp_path)
    ledger.register(REQUEST)

    def unavailable(_repo):
        raise RuntimeError("Actions authentication unavailable")

    monkeypatch.setattr(native.GhTransport, "from_cli", unavailable)
    args = ["--planning", str(tmp_path), "admit"]
    assert native.main([*args, "ordinary"]) == 2
    assert '"hold": []' in capsys.readouterr().out
    assert native.main([*args, "repair"]) == 0


@pytest.mark.parametrize("missing", [False, True], ids=["changed", "removed"])
def test_windows_selector_drift_preserves_darwin_assertion_evidence(missing):
    class Reads:
        def attempt(self, attempt):
            return {
                "head_sha": TESTED,
                "workflow_id": native.WORKFLOW_ID,
                "path": native.WORKFLOW,
                "head_branch": "trunk",
                "event": "schedule",
                "repository": {"id": native.REPOSITORY_ID},
                "head_repository": {"id": native.REPOSITORY_ID},
                "created_at": "2026-12-04T06:13:02Z",
                "updated_at": "2026-12-04T06:27:02Z",
                "status": "completed",
                "conclusion": "failure",
            }

        def jobs(self, attempt):
            return (
                {
                    "head_sha": TESTED,
                    "name": native.MAC_JOB,
                    "conclusion": "failure",
                    "steps": [
                        {
                            "name": native.CHECKS["darwin-filesystem"][1],
                            "conclusion": "failure",
                        },
                    ],
                },
            )

    class Transport:
        def rest(self, route):
            if route == "git/ref/heads/trunk":
                return native.canonical({"object": {"sha": TESTED}})
            path = route.removeprefix("contents/").split("?")[0]
            if missing and path == native.WINDOWS_WORKFLOW:
                raise native.GitHubTransportError(
                    "not-found", "workflow path not found", 404
                )
            sha = (
                native.WORKFLOW_BLOBS[path]
                if path != native.WINDOWS_WORKFLOW
                else "a" * 40
            )
            return native.canonical({"sha": sha})

    sweep = native.Sweep(Transport())
    sweep.reads = Reads()
    sweep.ancestor = lambda base, head: base == head
    failure = {"state": "failure", "tests": ["fs::watch"]}
    sweep.artifact_report = lambda *_: failure
    checks = sweep.inspect(REQUEST, native.Attempt(RUN, 1))["checks"]
    assert checks["darwin-filesystem"] == failure
    assert checks["windows-wheel"]["state"] == "unverified"


def test_historical_selector_drift_is_resolved_by_newer_verified_coverage(tmp_path):
    ledger = native.Ledger(tmp_path)
    request = REQUEST | {"checks": ["darwin-filesystem"]}
    ledger.register(request)
    previous = {
        "run": RUN,
        "attempt": 1,
        "tested": TESTED,
        "observed_at": "2026-12-04T06:27:02Z",
        "checks": {
            "darwin-filesystem": {
                "state": "unverified",
                "reason": "workflow definition drift",
            }
        },
    }
    later = previous | {
        "run": RUN + 1,
        "observed_at": "2026-12-04T08:00:00Z",
        "checks": {"darwin-filesystem": {"state": "success", "tests": ["fs::watch"]}},
    }

    class Sweep:
        def recent(self, _earliest):
            return [
                (native.Attempt(RUN, 1), TESTED, "2026-12-04T06:13:02Z"),
                (native.Attempt(RUN + 1, 1), TESTED, "2026-12-04T07:50:02Z"),
            ]

        def ancestor(self, _base, _head):
            return True

        def inspect(self, _request, attempt):
            return previous if attempt.run == RUN else later

    assert native.refresh(ledger, Sweep()) == []
    assert native.refresh(ledger, Sweep()) == []
    assert len(ledger.observations()) == 2
