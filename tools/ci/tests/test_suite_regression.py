"""Exercise exact coverage and integration gate boundaries with in-memory data."""

from types import SimpleNamespace

import pytest

from tools.ci.suite_regression import (
    coverage_failures,
    integration_failure,
    suite_counts,
)


@pytest.mark.parametrize(
    "lines, arcs, expected",
    [
        ((91, 100), (91, 100), []),
        ((90, 100), (91, 100), ["line"]),
        ((91, 100), (90, 100), ["branch"]),
        ((89999, 100000), (90001, 100000), ["line"]),
        ((91, 100), (0, 0), []),
    ],
)
def test_threshold_uses_unrounded_applicable_metrics(lines, arcs, expected):
    path = "packages/aitm-core/src/aitm_core/example.py"
    record = SimpleNamespace(
        summary=dict(
            zip(
                ("covered_lines", "num_statements", "covered_branches", "num_branches"),
                (*lines, *arcs),
                strict=True,
            )
        ),
    )
    failures = coverage_failures([("core", path)], {"core": {path: record}})
    assert [entry.split()[-3] for entry in failures] == expected


def test_missing_protected_file_is_a_failure():
    path = "packages/aitm-core/src/aitm_core/example.py"
    assert coverage_failures([("core", path)], {"core": {}}) == [
        f"{path} has no measured coverage"
    ]


@pytest.mark.parametrize(
    "integration, total, fails", [(8, 100, False), (9, 100, True), (801, 10000, True)]
)
def test_integration_cap_is_inclusive(integration, total, fails):
    assert bool(integration_failure(integration, total)) is fails


def test_suite_counts_unique_nodes_and_preserves_boundary_classification():
    usage = "packages/aitm-usage/tests/test_sample.py::test_example"
    unit = "packages/aitm-core/tests/unit/test_sample.py::test_example"
    git = "packages/aitm-core/tests/integration/test_sample.py::test_example"
    tooling = "packages/aitm-core/tests_tooling/test_sample.py::test_example"
    native = "packages/aitm-usage/windows-tests/test_sample.py::test_example"
    collections = {
        host: {
            "catalog": [usage],
            "core": [unit, git],
            "core-tooling": [tooling],
            "boundary": [native],
        }
        for host in ("linux", "darwin")
    }
    catalogs = {host: {usage: "local-integration"} for host in collections}
    assert suite_counts(collections, catalogs, {tooling: "fast-unit"}) == (3, 5)
    with pytest.raises(ValueError, match="unclassified"):
        suite_counts(collections, catalogs, {})
    collections["darwin"]["catalog"] = []
    with pytest.raises(ValueError, match="collection drift"):
        suite_counts(collections, catalogs, {tooling: "fast-unit"})


def test_target_manifest_refuses_a_same_size_replacement():
    substitute = (
        "component,path\n"
        + "".join(
            f"core,packages/aitm-core/src/aitm_core/other_{n}.py\n" for n in range(162)
        )
    ).encode()
    from tools.ci.suite_regression import _protected_paths

    with pytest.raises(ValueError, match="pinned #1045 inventory"):
        _protected_paths(substitute)


def test_story_charges_native_integration_without_unverified_unit_credit():
    from tools.ci import suite_regression as gate

    groups = {
        "catalog": ["test.py::shared"],
        "core": [],
        "core-tooling": [],
        "boundary": [],
    }
    catalogs = {
        "linux": {"test.py::shared": "fast-unit"},
        "darwin": {
            "test.py::shared": "fast-unit",
            "test.py::extra": "fast-unit",
            "test.py::native": "systems-integration",
        },
    }
    assert gate.story_counts(groups, catalogs, {}) == (1, 2)
    with pytest.raises(ValueError, match="collection drift"):
        gate.story_counts({**groups, "catalog": []}, catalogs, {})
