import stat
import sys
from contextlib import nullcontext
from unittest.mock import Mock

import pytest

from tools.ci import category_sweep as sweep
from tools.ci import hosted_category_sweep as hosted

COMMON = "packages/aitm-usage/tests/test_case.py::test_common"
MAC_ONLY = "packages/aitm-usage/tests/test_case.py::test_errno[45]"
LINUX_ONLY = "packages/aitm-usage/tests/test_case.py::test_errno[95]"
NATIVE = "packages/aitm-usage/native-tests/test_case.py::test_host"


def test_hosted_assignment_covers_exact_union_and_runs_native_on_darwin():
    linux = {
        COMMON: "fast-unit",
        NATIVE: "systems-integration",
        LINUX_ONLY: "local-integration",
    }
    darwin = {
        COMMON: "fast-unit",
        NATIVE: "systems-integration",
        MAC_ONLY: "local-integration",
    }
    assert hosted.allocate(linux, darwin) == {
        ("linux", "fast-unit"): {"product": [COMMON]},
        ("linux", "local-integration"): {"product": [LINUX_ONLY]},
        ("darwin", "local-integration"): {"product": [MAC_ONLY]},
        ("darwin", "systems-integration"): {"native": [NATIVE]},
    }


def test_hosted_reconciliation_refuses_missing_or_unexpected_artifacts(tmp_path):
    assignments = {("linux", "fast-unit"): {"product": [COMMON]}}
    (tmp_path / "darwin-fast-unit").mkdir()
    (tmp_path / "unexpected.txt").touch()
    with pytest.raises(sweep.Refusal, match="missing or unexpected.*unexpected.txt"):
        hosted.aggregate(
            assignments,
            {"commit": "source", "tree": "tree"},
            {"attempt": "2"},
            tmp_path,
        )


def test_attempt_is_included_in_worker_plan_binding():
    source = {"commit": "source", "tree": "tree"}
    args = (source, ("linux", "fast-unit"), {"product": [COMMON]})
    one = hosted.slot_plan(*args, {"run_id": "123", "attempt": "1"})
    two = hosted.slot_plan(*args, {"run_id": "123", "attempt": "2"})
    assert sweep.digest(sweep.encoded(one)) != sweep.digest(sweep.encoded(two))
    assert hosted.artifact_name(args[1], one["run"]) != hosted.artifact_name(
        args[1], two["run"]
    )


def test_scheduled_category_receipts_are_linux_only():
    linux = {COMMON: "fast-unit", NATIVE: "systems-integration"}
    darwin = {
        COMMON: "fast-unit",
        MAC_ONLY: "local-integration",
        NATIVE: "systems-integration",
    }

    assert hosted.category_assignments(linux, darwin) == {
        ("linux", "fast-unit"): {"product": [COMMON]}
    }


def test_hosted_execute_uses_private_output_and_writes_exact_timing(
    tmp_path, monkeypatch
):
    repository = tmp_path / "checkout"
    source = {"commit": "source", "tree": "tree"}
    context = {"run_id": "123", "attempt": "2"}
    slot = (sys.platform, "fast-unit")
    profiles = {"product": [COMMON]}
    output = tmp_path / "artifact"
    scratch, short_scratch = tmp_path / "scratch", tmp_path / "short"
    collect = Mock(return_value=profiles)
    worker = Mock(return_value=(2.25, 3.5))
    directories = Mock(wraps=sweep.scratch_filesystem)
    receipts = Mock(wraps=sweep.receipt_filesystem)
    monkeypatch.setattr(sweep, "scratch_filesystem", directories)
    monkeypatch.setattr(sweep, "receipt_filesystem", receipts)
    monkeypatch.setattr(
        sweep, "isolated_roots", lambda: nullcontext((scratch, short_scratch))
    )
    monkeypatch.setattr(sweep, "collect_profiles", collect)
    monkeypatch.setattr(sweep, "run_worker", worker)
    monkeypatch.setattr(hosted.signal, "signal", Mock())
    monkeypatch.setattr(hosted, "monotonic", Mock(side_effect=[10, 11.5, 12]))

    args = (repository, source, context, {COMMON: "fast-unit"}, slot, profiles, output)
    hosted.execute(*args)

    plan = hosted.slot_plan(source, slot, profiles, context)
    plan_sha256 = sweep.digest(sweep.encoded(plan)).encode()
    expected = (
        b'{\n  "execution_seconds": 3.5,\n  "plan_sha256": "'
        + plan_sha256
        + b'",\n  "setup_seconds": 3.75\n}\n'
    )
    timing = output / "timing.json"
    directories.create.assert_called_once_with(output)
    receipts.write.assert_called_once_with(timing, expected)
    assert stat.S_IMODE(output.stat().st_mode) == 0o700
    assert timing.read_bytes() == expected
    collect.assert_called_once_with(repository, source, scratch, short_scratch)
    worker.assert_called_once_with(
        repository, scratch, short_scratch, output / "fast-unit", plan, "fast-unit"
    )

    with pytest.raises(FileExistsError):
        hosted.execute(*args)
    assert timing.read_bytes() == expected
    assert worker.call_count == receipts.write.call_count == 1


def test_hosted_aggregate_cli_writes_exact_result_through_selected_filesystem(
    tmp_path, monkeypatch
):
    repository = tmp_path / "checkout"
    artifacts, report = tmp_path / "artifacts", tmp_path / "summary.json"
    source = {"commit": "source", "tree": "tree"}
    context = {"run_id": "123", "attempt": "2"}
    receipt = Mock(wraps=sweep.receipt_filesystem)
    aggregate = Mock(return_value={"tested": 3, "slots": {"fast-unit": {}}})
    monkeypatch.setattr(sweep, "checkout_git", Mock(root=Mock(return_value=repository)))
    monkeypatch.setattr(sweep, "identity", Mock(return_value=source))
    monkeypatch.setattr(hosted, "github_context", Mock(return_value=context))
    monkeypatch.setattr(sweep, "read_catalog", Mock(return_value={COMMON: "fast-unit"}))
    monkeypatch.setattr(sweep, "receipt_filesystem", receipt)
    monkeypatch.setattr(hosted, "aggregate", aggregate)
    monkeypatch.setattr(
        sys, "argv", ["hosted", "aggregate", str(artifacts), str(report)]
    )

    assert hosted.main() == 0

    expected = b'{\n  "slots": {\n    "fast-unit": {}\n  },\n  "tested": 3\n}\n'
    receipt.write.assert_called_once_with(report, expected)
    assert report.read_bytes() == expected
    aggregate.assert_called_once_with(
        {("linux", "fast-unit"): {"product": [COMMON]}}, source, context, artifacts
    )
