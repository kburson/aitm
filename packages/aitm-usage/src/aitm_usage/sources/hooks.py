"""Bounded, best-effort wake messages for the private local monitor."""

import json
import sys
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from time import monotonic

from .. import monitor_registry
from ..local_ipc import (
    _FRAME_BYTES,
    _SOCKET_SECONDS,
    NativeWakeTransport,
    WakeTransport,
    _read_frame,
)
from ..monitor_types import MonitorProvider
from ..types import SourceRef

_LOCATOR_BYTES = 1024


class WakeKind(StrEnum):
    CHANGE = "change"
    STOP = "stop"
    PARK = "park"


class WakeDisposition(StrEnum):
    SENT = "sent"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class HookEvent:
    kind: WakeKind
    provider: MonitorProvider | None = None
    locator: str | None = None
    session: SourceRef | None = None


def _frame(event: HookEvent) -> bytes:
    if type(event) is not HookEvent or type(event.kind) is not WakeKind:
        raise ValueError("Invalid wake frame")
    data = {"v": 1, "kind": event.kind.value}
    if event.kind is WakeKind.PARK:
        if (
            type(event.session) is not SourceRef
            or event.provider is not None
            or event.locator is not None
        ):
            raise ValueError("Invalid park frame")
        data["session"] = event.session.value
    else:
        if (
            type(event.provider) is not MonitorProvider
            or type(event.locator) is not str
            or not event.locator
            or "\0" in event.locator
            or len(event.locator.encode("utf-8")) > _LOCATOR_BYTES
            or event.session is not None
        ):
            raise ValueError("Invalid wake locator")
        data.update(provider=event.provider.value, locator=event.locator)
    frame = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    encoded = frame.encode("ascii") + b"\n"
    if len(encoded) > _FRAME_BYTES:
        raise ValueError("Wake frame is too large")
    return encoded


def _parse_frame(raw: bytes) -> HookEvent:
    if len(raw) > _FRAME_BYTES or not raw.endswith(b"\n"):
        raise ValueError("Invalid wake frame")
    try:
        data = json.loads(raw.decode("utf-8"))
    except RecursionError:
        raise ValueError("Invalid wake frame") from None
    if type(data) is not dict or type(data.get("v")) is not int or data["v"] != 1:
        raise ValueError("Invalid wake frame")
    try:
        kind = WakeKind(data["kind"])
        event = (
            HookEvent(kind, session=SourceRef(data["session"]))
            if kind is WakeKind.PARK
            else HookEvent(kind, MonitorProvider(data["provider"]), data["locator"])
        )
        if _frame(event) != raw:
            raise ValueError("Wake frame is not canonical")
        return event
    except (KeyError, TypeError, ValueError):
        raise ValueError("Invalid wake frame") from None


class HookSender:
    """Send a bounded wake without waiting for processing or provider output."""

    def __init__(
        self, root: Path | None = None, *, transport: WakeTransport | None = None
    ) -> None:
        self._root = monitor_registry.default_monitor_root() if root is None else root
        self._transport = NativeWakeTransport() if transport is None else transport

    def notify(self, event: HookEvent) -> WakeDisposition:
        try:
            data = _frame(event)
        except ValueError:
            return WakeDisposition.UNAVAILABLE
        return (
            WakeDisposition.SENT
            if self._transport.send(self._root, data)
            else WakeDisposition.UNAVAILABLE
        )


def main() -> int:
    try:
        event = _parse_frame(
            _read_frame(sys.stdin.fileno(), monotonic() + _SOCKET_SECONDS)
        )
    except (OSError, ValueError):
        return 0
    HookSender().notify(event)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
