"""Installed commands for an explicitly enrolled delivery recorder."""

import json
import sys
from pathlib import Path
from uuid import UUID

from ..types import _unique_fields
from .delivery_capture import (
    MAX_BUNDLE,
    CaptureFault,
    DeliveryRecorder,
    DeliveryScope,
    decode_capture,
    run_work,
    verify_bundle,
)
from .delivery_publication import publish_delivery


def add_delivery_command(commands):
    parser = commands.add_parser(
        "delivery", help="record and verify managed delivery boundaries"
    )
    parser.add_argument("--story", required=True, type=int)
    parser.add_argument("--cycle", required=True, type=UUID)
    actions = parser.add_subparsers(dest="delivery_action", required=True)
    record = actions.add_parser(
        "record", help="append an enrolled workflow observation"
    )
    record.add_argument("event")
    record.add_argument("assignment")
    record.add_argument("kind")
    record.add_argument("--facts", default="{}")
    run = actions.add_parser("run", help="commit work intent and supervise a process")
    for field in ("assignment", "operation", "role", "source"):
        run.add_argument(field)
    run.add_argument("argv", nargs="+")
    for action in ("status", "checkpoint", "export"):
        actions.add_parser(action)
    verify = actions.add_parser("verify")
    verify.add_argument("bundle", type=Path)
    verify.add_argument("expected", type=Path)
    publish = actions.add_parser("publish")
    publish.add_argument("repository", type=Path)
    publish.add_argument("authorized_remote")
    for command in (verify, publish):
        command.add_argument(
            "--child-checkpoint", type=Path, action="append", default=[]
        )


def _read(path: Path) -> bytes:
    with path.open("rb") as stream:
        content = stream.read(MAX_BUNDLE + 1)
    if len(content) > MAX_BUNDLE:
        raise CaptureFault("delivery evidence exceeds the size limit")
    return content


def _mark(path: Path) -> dict:
    return decode_capture(_read(path).removesuffix(b"\n"))


def _emit(value):
    print(json.dumps(value, separators=(",", ":"), sort_keys=True))
    return 0


def run_delivery_command(args) -> int:
    scope = DeliveryScope(args.project, args.story, args.cycle)
    recorder = DeliveryRecorder(args.database)
    match args.delivery_action:
        case "record":
            facts = json.loads(args.facts, object_pairs_hook=_unique_fields)
            if type(facts) is not dict:
                raise CaptureFault("expected a JSON object for event facts")
            result = recorder.append(
                scope, args.event, args.assignment, args.kind, **facts
            )
            return _emit({"created": result.created, "record": result.record})
        case "run":
            result = run_work(
                recorder,
                scope,
                args.operation,
                args.assignment,
                args.role,
                args.source,
                args.argv,
            )
            _emit(
                {
                    "scope": scope.wire(),
                    "operation": args.operation,
                    "exit_code": result.exit_code,
                    "outcome": result.outcome,
                    "replay": result.replay,
                }
            )
            if result.exit_code is None:
                return 3
            return (
                128 - result.exit_code if result.exit_code < 0 else result.exit_code
            ) & 255
        case "status":
            return _emit(recorder.status(scope))
        case "checkpoint":
            return _emit(recorder.checkpoint(scope))
        case "export":
            sys.stdout.buffer.write(recorder.bundle(scope))
            return 0
        case "verify":
            expected = _mark(args.expected)
            if type(expected) is not dict or expected.get("scope") != scope.wire():
                raise CaptureFault(
                    "independent producer checkpoint belongs to a different cycle"
                )
            rows = verify_bundle(
                _read(args.bundle),
                expected,
                [_mark(path) for path in args.child_checkpoint],
            )
            return _emit(
                {
                    "managed_capture": "verified",
                    "events": len(rows),
                    "external_qualification": "unverified",
                }
            )
        case "publish":
            path, tip = publish_delivery(
                recorder,
                scope,
                args.repository,
                args.authorized_remote,
                child_checkpoints=[_mark(path) for path in args.child_checkpoint],
            )
            return _emit(
                {
                    "path": path,
                    "planning_tip": tip,
                    "managed_capture": "verified",
                    "external_qualification": "unverified",
                }
            )
    raise CaptureFault("unknown delivery action")
