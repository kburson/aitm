"""Capture the guarded pytest inventory and executed phases without timing imports."""

from collections import Counter
from json import dumps
from pathlib import Path

import pytest


class UnitReceipt:
    def __init__(self, path):
        self.path = Path(path)
        self.collections = {}
        self.calls = Counter()
        self.unsuccessful = []

    def pytest_collection_finish(self, session):
        if session.items:
            self.collections["local"] = [item.nodeid for item in session.items]

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, node, ids):
        self.collections[node.gateway.id] = list(ids)

    def pytest_runtest_logreport(self, report):
        if not report.passed:
            self.unsuccessful.append([report.nodeid, report.when, report.outcome])
        if report.when == "call" and report.passed:
            self.calls[report.nodeid] += 1

    def pytest_sessionfinish(self, session, exitstatus):
        self.path.write_text(
            dumps(
                {
                    "collections": self.collections,
                    "calls": dict(self.calls),
                    "unsuccessful": self.unsuccessful,
                    "exitstatus": int(exitstatus),
                }
            ),
            encoding="utf-8",
        )


def pytest_addoption(parser):
    parser.addoption("--c52-unit-receipt")


def pytest_configure(config):
    if (path := config.getoption("--c52-unit-receipt")) and not hasattr(
        config, "workerinput"
    ):
        config.pluginmanager.register(UnitReceipt(path))
