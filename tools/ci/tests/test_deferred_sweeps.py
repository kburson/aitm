"""Test decisions with injected Actions evidence, without network or filesystem I/O."""

from datetime import datetime, timedelta, timezone

import pytest

from tools.ci import deferred_sweeps as monitor

NOW = datetime(2026, 12, 17, 18, tzinfo=timezone.utc)


def run(**changes):
    return dict(
        {
            "id": 12,
            "workflow_id": 440987598,
            "path": ".github/workflows/coverage-pages.yml",
            "event": "workflow_dispatch",
            "head_branch": "trunk",
            "head_sha": "a" * 40,
            "repository": {"id": 1450406435},
            "head_repository": {"id": 1450406435},
            "status": "completed",
            "conclusion": "failure",
            "run_attempt": 1,
            "created_at": "2026-12-17T17:00:00Z",
            "updated_at": "2026-12-17T17:15:00Z",
        },
        **changes,
    )


def job(
    name,
    result="success",
    step="Collect pytest node IDs from the exact pull request tree",
):
    return dict(
        id=31,
        name=name,
        conclusion=result,
        runner_name="host",
        steps=[dict(name=step, conclusion=result)],
    )


def inventory():
    return [
        job("Collect full test inventory (linux)"),
        job("Collect full test inventory (darwin)"),
        job(
            "Integration cap and #1045 coverage floor",
            step="Enforce exact integration and per-file coverage thresholds",
        ),
        *(job(f"Measure {part} coverage") for part in ("core", "usage", "tooling")),
    ]


def test_routes_exclude_pr_publication_forks_and_other_sources():
    assert monitor.route(run()) == "inventory"
    for change in (
        dict(event="pull_request"),
        dict(event="workflow_run"),
        dict(head_branch="planning"),
        dict(head_repository={"id": 5}),
        dict(path="other"),
        dict(workflow_id=1),
    ):
        assert monitor.route(run(**change)) is None


def test_capacity_and_downstream_failure_never_create_a_defect():
    jobs = inventory()
    jobs[1].update(conclusion="cancelled", steps=[], runner_name="")
    jobs[2].update(conclusion="failure", steps=[])
    result = monitor.inspect(
        "inventory", run(), jobs, lambda _: pytest.fail("no test ran")
    )
    assert result.state == "capacity"
    assert result.passed == {"Linux"}
    assert monitor.retry(result)
    result.run["run_attempt"] = 3
    assert not monitor.retry(result)


def test_failed_test_beats_capacity_but_setup_is_not_a_test():
    jobs = inventory()
    jobs[1].update(conclusion="cancelled", steps=[], runner_name="")
    jobs[0] = job(jobs[0]["name"], "failure")

    def log(_):
        return "FAILED packages/x/test_sample.py::test_one - AssertionError"

    assert monitor.inspect("inventory", run(), jobs, log).state == "defect"
    jobs[0] = job(jobs[0]["name"], "failure", "Set up job")
    assert monitor.inspect("inventory", run(), jobs, log).state != "defect"


def test_full_success_requires_each_platform_and_compare_step():
    jobs = inventory()
    ok = run(conclusion="success")
    assert monitor.inspect("inventory", ok, jobs, None).state == "pass"
    for index in range(len(jobs)):
        assert (
            monitor.inspect(
                "inventory", ok, jobs[:index] + jobs[index + 1 :], None
            ).state
            != "pass"
        )
    jobs[2]["steps"] = []
    assert monitor.inspect("inventory", ok, jobs, None).state != "pass"


def test_stale_boundary_and_manual_exemption():
    assert not monitor.stale("native", NOW - timedelta(hours=23, minutes=59), NOW)
    assert monitor.stale("native", NOW - timedelta(hours=24), NOW)
    assert not monitor.stale("shadow", None, NOW)
    assert monitor.stale("wheel", None, NOW)


def test_repair_requires_merged_trunk_link_and_descendant_pass():
    failure = monitor.inspect("inventory", run(), [], None)
    pr = dict(
        merged_at="2026-12-17T17:20:00Z",
        base={"ref": "trunk"},
        merge_commit_sha="b" * 40,
        body="Repairs #51",
        number=99,
    )
    assert monitor.repair_for(51, [pr], failure.time) == pr
    assert monitor.repair_for(5, [pr], failure.time) is None
    assert monitor.repair_for(51, [dict(pr, merged_at=None)], failure.time) is None
    good = monitor.inspect(
        "inventory",
        run(conclusion="success", head_sha="c" * 40, created_at="2026-12-17T17:30:00Z"),
        inventory(),
        None,
    )
    assert not monitor.validates(good, pr, lambda a, b: False)
    assert monitor.validates(good, pr, lambda a, b: (a, b) == ("b" * 40, "c" * 40))
    assert not monitor.validates(failure, pr, lambda a, b: True)


def test_capacity_alert_clears_only_with_new_success():
    jobs = inventory()
    jobs[1].update(conclusion="cancelled", steps=[], runner_name="")
    queued = monitor.inspect("inventory", run(), jobs, None)
    assert monitor.incident([queued], monitor.ACTIVATION + timedelta(hours=23)) is None
    assert monitor.incident([queued], NOW + timedelta(days=1)) == "stale"
    passed = monitor.inspect(
        "inventory",
        run(conclusion="success", updated_at="2026-12-18T17:17:00Z"),
        inventory(),
        None,
    )
    assert monitor.incident([passed, queued], NOW + timedelta(days=1)) is None


def test_no_pass_timer_uses_rollout_even_if_new_attempts_keep_arriving():
    assert monitor.stale("inventory", None, NOW)
    assert not monitor.stale("fast", None, NOW)
    assert monitor.incident([], NOW, "inventory") == "stale"


def test_owner_attribution_requires_completed_story_and_matching_merged_pr():
    issue = dict(
        state="closed",
        state_reason="completed",
        body="https://github.com/kburson/aitm/pull/123",
    )
    pr = dict(
        number=123,
        merged_at="2026-12-17T10:00:00Z",
        base={"ref": "trunk"},
        merge_commit_sha="b" * 40,
    )
    assert monitor.attributed(issue, pr, "a" * 40, lambda a, b: True)
    assert not monitor.attributed(issue, pr, "a" * 40, lambda a, b: False)
    assert not monitor.attributed(
        dict(issue, body=issue["body"] + "4"), pr, "a" * 40, lambda a, b: True
    )
    assert not monitor.attributed(
        dict(issue, pull_request={}), pr, "a" * 40, lambda a, b: True
    )


class Inbox:
    def __init__(self):
        self.tickets = []
        self.notes = []
        self.requests = []
        self.pulls = []

    def write(self, method, path, **data):
        self.requests.append((method, path, data))
        if path == "issues":
            issue = dict(
                data,
                number=51,
                user={"id": 41898282},
                state="open",
                created_at=NOW.isoformat(),
            )
            self.tickets.append(issue)
            return issue
        if path == "issues/51":
            self.tickets[0].update(data)
        if path == "issues/51/comments":
            self.notes.append(dict(data, user={"id": 41898282}))

    def pages(self, path):
        if path.startswith("pulls?"):
            return self.pulls
        if path == "issues/51/comments":
            return self.notes
        raise AssertionError(path)

    def ancestor(self, a, b):
        return True


def test_defect_notifies_once_dispatches_once_and_requires_repaired_pass():
    from tools.ci.sweep_monitor import reconcile

    api = Inbox()
    bad = monitor.Observation("inventory", run(), "defect", set())

    def sync(observations):
        reconcile(
            api,
            "inventory",
            observations,
            api.tickets,
            monitor.ACTIVATION + timedelta(hours=23),
        )

    sync([bad])
    sync([bad])
    assert len(api.tickets) == 1
    assert api.tickets[0]["assignees"] == ["kburson"]
    assert "P1" in api.tickets[0]["title"]
    assert api.tickets[0]["state"] == "open"
    api.pulls = [
        dict(
            merged_at="2026-12-17T18:05:00Z",
            base={"ref": "trunk"},
            merge_commit_sha="b" * 40,
            body="Repairs #51",
            number=99,
        )
    ]
    sync([bad])
    sync([bad])
    assert len([p for _, p, _ in api.requests if p.endswith("/dispatches")]) == 1
    assert api.tickets[0]["state"] == "open"
    good = monitor.Observation(
        "inventory",
        run(
            id=13,
            created_at="2026-12-17T18:06:00Z",
            updated_at="2026-12-17T18:15:00Z",
            conclusion="success",
        ),
        "pass",
        {"Linux", "macOS", "Combined"},
    )
    sync([good, bad])
    assert api.tickets[0]["state"] == "closed"


def test_retry_is_bounded_and_never_assigns_a_defect_for_capacity():
    from tools.ci.sweep_monitor import reconcile

    api = Inbox()
    for attempt in (1, 2, 3):
        result = monitor.Observation(
            "inventory", run(run_attempt=attempt), "capacity", set()
        )
        reconcile(
            api,
            "inventory",
            [result],
            api.tickets,
            monitor.ACTIVATION + timedelta(hours=12),
        )
    assert [p for _, p, _ in api.requests] == ["actions/runs/12/rerun"] * 2
    assert not api.tickets


def test_replay_updates_only_the_bot_comment_and_never_mutates_advisory_body():
    from tools.ci.sweep_monitor import BOARD
    from tools.ci.sweep_monitor import monitor as publish

    class Repo(Inbox):
        def get(self, path):
            if path == "issues/418":
                return {"id": 6538300316}
            assert path == "git/ref/heads/trunk"
            return {"object": {"sha": "a" * 40}}

        def pages(self, path, field=None):
            if path == "issues/418/comments":
                return [
                    dict(user={"id": 5}, body=BOARD, id=1),
                    dict(user={"id": 41898282}, body=BOARD, id=2),
                ]
            return []

    api = Repo()
    publish(api, NOW)
    assert len(api.tickets) == 4
    assert api.requests[-1][:2] == ("PATCH", "issues/comments/2")
    assert "inventory | macOS" in api.requests[-1][-1]["body"]


def test_special_native_modes_do_not_replace_routine_platform_evidence():
    git = job(
        "darwin-git / observe",
        step="Calibrate and measure the native linked checkout witness",
    )
    win = job("windows / Windows wheel and canonical bytes", "skipped")
    ok = run(conclusion="success")
    result = monitor.inspect("native", ok, [git, win], None)
    assert result.scope == "diagnostic" and result.state == "pass"
    win["conclusion"] = "success"
    result = monitor.inspect("native", ok, [git, win], None)
    assert result.scope == "qualification" and result.state != "pass"


def test_queues_are_never_verified_and_missing_routine_runs_are_visible():
    assert monitor.inspect("wheel", run(status="queued"), [], None).state == "pending"
    assert (
        monitor.inspect("category", run(conclusion="success"), [], None).state != "pass"
    )
    assert (
        monitor.inspect("native", run(conclusion="success"), [], None).state != "pass"
    )
    assert (
        monitor.inspect("shadow", run(conclusion="success"), [], None).state != "pass"
    )
    assert monitor.inspect("fast", run(conclusion="success"), [], None).state != "pass"


def test_cancelled_run_is_not_restarted_after_intentional_cancellation():
    jobs = inventory()
    jobs[1].update(conclusion="cancelled", steps=[], runner_name="")
    assert not monitor.retry(
        monitor.inspect("inventory", run(conclusion="cancelled"), jobs, None)
    )


def test_temporary_outage_cannot_clear_a_defect_or_mask_stale_evidence():
    from tools.ci.sweep_monitor import reconcile

    api = Inbox()
    problem = monitor.Observation("native", run(), "capacity", set())
    reconcile(api, "native", [problem], api.tickets, NOW)
    assert len(api.tickets) == 1 and "Infrastructure" in api.tickets[0]["title"]
    good = monitor.Observation(
        "native", run(updated_at="2026-12-17T18:01:00Z"), "pass", {"macOS", "Windows"}
    )
    reconcile(api, "native", [good], api.tickets, NOW)
    assert api.tickets[0]["state"] == "closed"


def test_fast_requires_executed_receipt_and_matching_repair_admission():
    source = run(conclusion="success")
    jobs = [
        job(
            "bounded-fast-story-shadow",
            step="Verify reviewed input and run bounded shadow",
        )
    ]
    assert monitor.inspect("fast", source, jobs, None).state != "pass"
    receipt = dict(
        schema="aitm.ci-fast-story-shadow/v1",
        repository_id=1450406435,
        run_id=12,
        attempt=1,
        subject={"base": "a" * 40},
        planning_commit="d" * 40,
        mode="full-required",
        result=None,
    )
    assert monitor.inspect("fast", source, jobs, None, receipt).state != "pass"
    receipt.update(
        mode="selected",
        result=dict(
            selected=["check"], mandatory=["check"], outcomes={"check": "passed"}
        ),
    )
    selected = monitor.inspect("fast", source, jobs, None, receipt)
    assert selected.state == "pass"
    pr = dict(
        merged_at="2026-12-17T16:00:00Z", merge_commit_sha="b" * 40, body="Repairs #51"
    )
    for admission in ("", "\nAdmission " + "c" * 40):
        assert not monitor.validates(
            selected, dict(pr, body=pr["body"] + admission), lambda a, b: True
        )
    assert monitor.validates(
        selected, dict(pr, body="Admission " + "d" * 40), lambda a, b: True
    )
    receipt["result"]["outcomes"]["check"] = "skipped"
    assert monitor.inspect("fast", source, jobs, None, receipt).state != "pass"


def test_wheel_setup_wrapper_is_not_a_confirmed_product_failure():
    jobs = [
        job(
            "Core installed wheel (linux)",
            "failure",
            "Run the common suites against the supplied wheel",
        )
    ]
    wrapper = "QualificationError: uv returned 1\nFAILED packages/aitm-core/tests/packaging/test_wheel.py::test_installed_matrix\n1 failed in 2s"
    assert (
        monitor.inspect("wheel", run(), jobs, lambda _: wrapper).state == "investigate"
    )
    assert (
        monitor.inspect(
            "wheel",
            run(),
            jobs,
            lambda _: "FAILED tests/integration/test_cli.py::test_install\n" + wrapper,
        ).state
        == "defect"
    )


def test_stale_and_defect_have_independent_notifications():
    from tools.ci.sweep_monitor import reconcile

    api = Inbox()
    bad = monitor.Observation("native", run(), "defect", set())
    reconcile(api, "native", [bad], api.tickets, NOW)
    assert len(api.tickets) == 2
    assert any("Infrastructure" in ticket["title"] for ticket in api.tickets)


def test_late_failed_retry_overrides_earlier_pass_on_repaired_tree():
    good = monitor.Observation(
        "native", run(updated_at="2026-12-17T17:25:00Z"), "pass", {"macOS", "Windows"}
    )
    bad = monitor.Observation(
        "native",
        run(
            id=11,
            run_attempt=2,
            created_at="2026-12-17T16:00:00Z",
            updated_at="2026-12-17T17:27:00Z",
        ),
        "defect",
        set(),
    )
    assert (
        monitor.repair_pass(
            [good, bad],
            dict(merged_at="2026-12-17T15:00:00Z", merge_commit_sha="a" * 40),
            lambda a, b: True,
        )
        is None
    )


def test_binary_receipts_and_colored_logs_are_captured_without_terminal_output(
    monkeypatch, capsys
):
    from types import SimpleNamespace

    from tools.ci import sweep_monitor

    def execute(command, **kwargs):
        assert "--allow-escape-sequences" in command
        return SimpleNamespace(
            returncode=0, stdout=b"\x1b[31mFAILED sample.py::test_error\x1b[0m"
        )

    monkeypatch.setattr(sweep_monitor, "run_bounded", execute)
    api = sweep_monitor.GitHub(False)
    assert "FAILED sample.py" in api.logs(12)
    assert api.request("GET", "actions/artifacts/1/zip")
    assert capsys.readouterr().out == ""
