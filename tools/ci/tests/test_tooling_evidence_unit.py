"""Exercise phase ledgers and hosted evidence decisions with in-memory ports."""

import ast
import json
import sys
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from tia import import_scope, working_tree_report
from tia.snapshot import Change, Entry

from tools.ci import category_sweep, hosted_category_sweep, linux_git_phases


@pytest.mark.parametrize("clock_mode", ["monotonic", "wall"])
def test_phase_receipt_records_bound_clock_boundaries_without_leaking_nodeid(
    monkeypatch, clock_mode
):
    written = []

    class Receipt:
        def write_text(self, raw, *, encoding):
            assert encoding == "utf-8"
            written.append(json.loads(raw))

    monotonic_clock = iter(1000 * tick for tick in range(1, 10))
    wall_clock = iter(1000 * tick for tick in range(101, 110))
    monkeypatch.setattr(linux_git_phases, "monotonic_ns", lambda: next(monotonic_clock))
    monkeypatch.setattr(linux_git_phases, "time_ns", lambda: next(wall_clock))
    monkeypatch.setattr(linux_git_phases, "Path", lambda value: Receipt())
    monkeypatch.setattr(
        linux_git_phases,
        "os",
        SimpleNamespace(
            environ={
                linux_git_phases.PHASE_CLOCK: clock_mode,
                linux_git_phases.PHASE_LEDGER: "/fixture/ledger.json",
            },
            getpid=lambda: 91,
        ),
    )
    config = SimpleNamespace(stash={}, getoption=lambda name, default: 0)
    item = SimpleNamespace(config=config, nodeid="test_cli.py::test_private")
    linux_git_phases.pytest_configure(config)
    linux_git_phases.pytest_collection_finish(item)
    for hook in (
        linux_git_phases.pytest_runtest_setup,
        linux_git_phases.pytest_runtest_call,
        linux_git_phases.pytest_runtest_teardown,
    ):
        phase = hook(item)
        next(phase)
        with pytest.raises(StopIteration) as done:
            phase.send("upstream result")
        assert done.value.value == "upstream result"
    linux_git_phases.pytest_sessionfinish(item, pytest.ExitCode.TESTS_FAILED)

    offset = 1 if clock_mode == "monotonic" else 101
    digest = sha256(b"test_cli.py::test_private").hexdigest()
    assert written == [
        {
            "pid": 91,
            "exit_code": 1,
            "marks": [
                {"name": name, "micros": offset + index, "node": node}
                for index, (name, node) in enumerate(
                    [
                        ("collection", None),
                        ("between-tests", None),
                        ("setup", digest),
                        ("between-tests", None),
                        ("call", digest),
                        ("between-tests", None),
                        ("teardown", digest),
                        ("between-tests", None),
                        ("drain", None),
                    ]
                )
            ],
        }
    ]


@pytest.mark.parametrize(("workers", "attrs"), [(3, {}), (0, {"workerinput": {}})])
def test_phase_ledger_refuses_worker_or_parallel_controller(workers, attrs):
    config = SimpleNamespace(getoption=lambda name, default: workers, **attrs)
    with pytest.raises(pytest.UsageError, match="requires serial pytest"):
        linux_git_phases.pytest_configure(config)


_COMMIT = "1" * 40
_CONTEXT = {
    "GITHUB_REF": "refs/heads/trunk",
    "GITHUB_SHA": _COMMIT,
    "GITHUB_REPOSITORY": "example/project",
    "GITHUB_WORKFLOW_REF": "example/project/.github/workflows/sweep.yml@refs/heads/trunk",
    "GITHUB_RUN_ID": "1234",
    "GITHUB_RUN_ATTEMPT": "2",
    "GITHUB_EVENT_NAME": "schedule",
}
_NODE = "packages/aitm-usage/tests/test_example.py::test_selected"


def _sweep_input(monkeypatch):
    checkout = Path("/fixture/checkout")
    source = {"commit": _COMMIT}
    monkeypatch.setattr(hosted_category_sweep, "os", SimpleNamespace(environ=_CONTEXT))
    monkeypatch.setattr(
        category_sweep, "checkout_git", SimpleNamespace(root=lambda current: checkout)
    )
    monkeypatch.setattr(category_sweep, "identity", lambda candidate: source)
    monkeypatch.setattr(
        category_sweep, "read_catalog", lambda path, host: {_NODE: "fast-unit"}
    )
    return checkout, source


def test_hosted_matrix_picks_catalogued_linux_lane(monkeypatch, capsys):
    _sweep_input(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["hosted", "matrix"])
    assert hosted_category_sweep.main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "include": [
            {"host": "linux", "category": "fast-unit", "runner": "ubuntu-24.04"}
        ]
    }


def test_hosted_execute_refuses_receipt_inside_checkout_before_worker(
    monkeypatch, capsys
):
    checkout, _ = _sweep_input(monkeypatch)
    monkeypatch.setattr(Path, "resolve", lambda candidate: candidate)
    monkeypatch.setattr(
        hosted_category_sweep,
        "execute",
        lambda *args: pytest.fail("started worker before checking output custody"),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["hosted", "execute", "linux", "fast-unit", str(checkout / "receipt")],
    )
    assert hosted_category_sweep.main() == 1
    assert "output must be outside the source checkout" in capsys.readouterr().err


@pytest.mark.parametrize("matches", [True, False])
def test_hosted_category_receipt_preserves_test_and_child_counts(monkeypatch, matches):
    assignments = {("linux", "fast-unit"): {"product": [_NODE]}}
    context = {"attempt": "2"}
    source = {"commit": _COMMIT}
    planned = {
        "schema": category_sweep.PLAN_SCHEMA,
        "source": source,
        "run": context,
        "host": "linux",
        "lanes": {"fast-unit": {"product": [_NODE]}},
    }
    directory = Path("/fixture/receipts")
    artifact = directory / "category-a2-linux-fast-unit"
    children = dict(category_sweep.REQUIRED_CHILDREN)

    class Receipts:
        def iterdir(self):
            return iter([artifact])

        def __truediv__(self, name):
            return directory / name

    def verify(plan, selected, *, require_children):
        assert (plan, selected, require_children) == (planned, artifact, False)
        return {"plan_sha256": "accepted", "tested": 1, "children": children}

    timing = {"plan_sha256": "accepted" if matches else "stale", "setup_seconds": 1}
    monkeypatch.setattr(category_sweep, "verify", verify)
    monkeypatch.setattr(category_sweep, "read", lambda path: timing)
    if not matches:
        with pytest.raises(category_sweep.Refusal, match="stale timing"):
            hosted_category_sweep.aggregate(assignments, source, context, Receipts())
        return
    result = hosted_category_sweep.aggregate(assignments, source, context, Receipts())
    assert result["status"] == "pass" and result["tested"] == 1
    assert result["children"] == children
    assert result["slots"]["linux-fast-unit"]["timing"] == timing
    assert "fast-unit" not in result["empty_categories"]


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "from importlib import import_module\n"
            "def load(name):\n    return import_module(name)\n",
            None,
        ),
        (
            "from importlib import import_module\n"
            "def load(flag):\n"
            "    if flag:\n        name = 'policy.model'\n"
            "    return import_module(name)\n",
            None,
        ),
        (
            "from importlib import import_module\n"
            "match data:\n    case {**import_module}:\n        pass\n"
            "target = import_module('policy.model')\n",
            None,
        ),
        ("from ordinary import import_module\nimport_module('policy.model')\n", None),
        (
            "from ordinary import load as import_module\nimport_module('policy.model')\n",
            None,
        ),
        ("importlib = other\nimportlib.import_module('policy.model')\n", None),
        ("import importlib\nimportlib.util.cache_from_source('policy.model')\n", None),
        ("import importlib\nimportlib.reload('policy.model')\n", None),
        ("import importlib\nimportlib.import_module('.relative')\n", None),
        (
            "from importlib import import_module\n"
            "unrelated = files\n"
            "target = import_module('policy.model')\n",
            ("policy.model",),
        ),
    ],
)
def test_import_scope_bounds_only_proven_absolute_loader(source, expected):
    assert import_scope.dynamic_modules(ast.parse(source)) == expected


def test_working_tree_report_refuses_a_local_change_already_in_delivery():
    tracked = working_tree_report._PATH
    change = Change("M", Entry(tracked, "100644", "a"), Entry(tracked, "100644", "b"))
    after = SimpleNamespace(
        changes=(change,),
        provenance=SimpleNamespace(
            staged_changes=(), unstaged_changes=(change,), committed_changes=(change,)
        ),
    )
    with pytest.raises(working_tree_report._Unavailable, match="no-local-change"):
        working_tree_report._admitted_change(after)
