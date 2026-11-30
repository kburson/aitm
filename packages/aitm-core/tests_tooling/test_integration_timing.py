"""Test the ten-second integration warning without wall-clock sleeps."""

import json
from types import SimpleNamespace

from tools.ci.pytest_evidence import SlowIntegrationObserver


def test_setup_call_and_teardown_sum_to_strict_warning_threshold(tmp_path, capsys):
    destination = tmp_path / "slow.json"
    observer = SlowIntegrationObserver(destination)
    boundary = "tests/test_git.py::test_boundary"
    slow = "tests/test_git.py::test_slow[2%]"
    for node, durations in ((boundary, (1, 8, 1)), (slow, (1, 8, 1.25))):
        for when, duration in zip(
            ("setup", "call", "teardown"), durations, strict=True
        ):
            observer.pytest_runtest_logreport(
                SimpleNamespace(nodeid=node, when=when, duration=duration)
            )
    observer.pytest_sessionfinish()

    assert json.loads(destination.read_bytes()) == {
        "threshold_seconds": 10,
        "timed": 2,
        "warnings": [{"nodeid": slow, "seconds": 10.25}],
    }
    output = capsys.readouterr().out
    assert boundary not in output
    assert "::warning title=Slow integration test::" in output
    assert "test_slow[2%25] took 10.250s" in output


def test_report_write_failure_cannot_fail_the_suite(tmp_path, capsys):
    missing_parent = tmp_path / "missing" / "slow.json"
    SlowIntegrationObserver(missing_parent).pytest_sessionfinish()
    assert (
        "::warning title=Integration timing report unavailable::"
        in capsys.readouterr().out
    )
