"""Shared fixtures for the watcher unit and native contract cases."""

from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_usage import host_watch
from aitm_usage.host_watch import WatchKind, WatchRoot, WatchSet
from aitm_usage.types import SourceRef


def _root(path, label="root"):
    path = path.resolve()
    info = path.stat()
    key = SourceRef(f"hmac-sha256:{'a' * 64}:{sha256(label.encode()).hexdigest()}")
    return WatchRoot(key, path, (info.st_dev, info.st_ino))


def _next(watches, predicate, *, timeout=4.0):
    deadline = monotonic() + timeout
    while (remaining := deadline - monotonic()) > 0:
        for event in watches.events(min(remaining, 0.25)):
            if predicate(event):
                return event
    pytest.fail("Expected watch event was not observed")


def _startup(watches, root):
    assert any(
        item.key == root.key
        and item.kind is WatchKind.RECONCILE
        and item.reason == "startup"
        for item in watches.events(0)
    )


def _observed_watch(monkeypatch, *names, max_events=256):
    roots = tuple(
        WatchRoot(
            SourceRef(f"hmac-sha256:{'a' * 64}:{sha256(name.encode()).hexdigest()}"),
            Path("/fixture") / name,
            (1, index),
        )
        for index, name in enumerate(names, start=2)
    )
    directories = {root.path: ((1, 1, 0), (*root.identity, 0)) for root in roots}
    native = Mock()
    native.alive.return_value = True
    backend = Mock(return_value=native)

    def directory(selected):
        observation = directories[selected]
        if isinstance(observation, OSError):
            raise observation
        return nullcontext((90, observation, ()))

    monkeypatch.setattr(host_watch, "_directory", directory)
    monkeypatch.setattr(host_watch, "_Darwin", backend)
    monkeypatch.setattr(
        host_watch, "platform", SimpleNamespace(system=lambda: "Darwin")
    )
    watches = WatchSet(roots, max_events=max_events)
    assert watches._darwin is native and not watches._fallback
    return SimpleNamespace(
        roots=roots,
        directories=directories,
        native=native,
        watches=watches,
        notify=backend.call_args.args[1],
    )
