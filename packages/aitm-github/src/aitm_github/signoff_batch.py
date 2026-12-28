"""Reconcile signoff from current project values and one local before-image."""

import json
from dataclasses import asdict

from aitm_core.store.gate import _atomic_write
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

from .configured import require

FIELDS = ("actual", "actual-coverage", "disposition", "cost")


class SignoffBatch:
    fields = FIELDS

    def __init__(self, board, scope, previous, terminal, pending, send):
        self.board = board
        self.scope = scope
        self.previous = previous
        self.terminal = terminal
        self.pending = pending
        self.send = send
        self.rows = None
        self.audit = {}

    def refresh(self):
        issue, _, self.rows = self.board.state(self.scope.item)
        self.closed = issue["state"] == "CLOSED"
        self.status = self.observe("status").value
        require(self.status in (self.previous, self.terminal))
        require(not self.closed or issue["stateReason"] == "COMPLETED")
        require(self.status != self.terminal or self.closed)

    def observe(self, name):
        if self.rows is None:
            self.refresh()
        return self.board.value(self.scope.item, name, self.rows)

    def update(self, key, value):
        body = self.board.mutation(self.scope.item, key, value)
        self.send("POST", "graphql", body)

    def apply(self, targets):
        require(set(targets) <= set(FIELDS))
        self.refresh()
        current = {key: self.observe(key).value for key in targets}
        try:
            saved = json.loads(STATE_FILESYSTEM.read(self.pending))
            require(
                saved["scope"] == asdict(self.scope) and saved["targets"] == targets
            )
            before = saved["before"]
        except FileNotFoundError:
            require(not self.closed)
            before = current
            _atomic_write(
                self.pending,
                dict(scope=asdict(self.scope), before=before, targets=targets),
            )
        for key, value in targets.items():
            if current[key] != value:
                require(not self.closed and current[key] == before[key])
                self.update(key, value)
        self.refresh()
        for key, value in targets.items():
            actual = self.observe(key).value
            require(actual == value)
            self.audit[key] = dict(
                before=before[key],
                after=actual,
                result="unchanged" if before[key] == actual else "updated",
            )

    def finish(self):
        if not self.closed:
            self.send(
                "PATCH",
                f"repos/{self.scope.repo}/issues/{self.scope.story}",
                dict(state="closed", state_reason="completed"),
            )
            self.refresh()
            require(self.closed)
        if self.status != self.terminal:
            self.update("status", self.terminal)
            self.refresh()
        require(self.closed and self.status == self.terminal)
        self.audit["issue"] = dict(before="OPEN", after="COMPLETED", result="updated")
        self.audit["status"] = dict(
            before=self.previous, after=self.terminal, result="updated"
        )
        return True

    def published(self):
        STATE_FILESYSTEM.remove(self.pending, missing_ok=True)
