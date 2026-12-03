"""Label serial pytest phases for the Linux process observer."""

import json
import os
from hashlib import sha256
from pathlib import Path
from time import time_ns

import pytest

from tools.ci.linux_git_observer import PHASE_LEDGER

_PHASES = pytest.StashKey()


class PhaseObserver:
    def __init__(self, destination):
        self.destination = destination
        self.marks = []

    def mark(self, name, node=None):
        digest = None if node is None else sha256(node.encode()).hexdigest()
        self.marks.append(dict(micros=time_ns() // 1000, name=name, node=digest))

    def finish(self, exit_code):
        self.mark("drain")
        self.destination.write_text(
            json.dumps(
                dict(pid=os.getpid(), marks=self.marks, exit_code=int(exit_code))
            ),
            encoding="utf-8",
        )


def pytest_configure(config):
    if config.getoption("numprocesses", default=0) or hasattr(config, "workerinput"):
        raise pytest.UsageError("Git process observation requires serial pytest")
    config.stash[_PHASES] = PhaseObserver(Path(os.environ[PHASE_LEDGER]))
    config.stash[_PHASES].mark("collection")


def pytest_collection_finish(session):
    session.config.stash[_PHASES].mark("between-tests")


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    observer = item.config.stash[_PHASES]
    observer.mark("setup", item.nodeid)
    try:
        return (yield)
    finally:
        observer.mark("between-tests")


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    observer = item.config.stash[_PHASES]
    observer.mark("call", item.nodeid)
    try:
        return (yield)
    finally:
        observer.mark("between-tests")


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_teardown(item):
    observer = item.config.stash[_PHASES]
    observer.mark("teardown", item.nodeid)
    try:
        return (yield)
    finally:
        observer.mark("between-tests")


def pytest_sessionfinish(session, exitstatus):
    session.config.stash[_PHASES].finish(exitstatus)
