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
    observed = native.inspect_jobs(jobs, REQUEST["checks"], lambda _: None)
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
