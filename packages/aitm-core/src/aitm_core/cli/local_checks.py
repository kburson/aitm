"""Explicit private profile. Never discover a journal or fall back to lifecycle APIs."""

import json
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from uuid import uuid4

from aitm_core.local_checks.inputs import Conflict, Selection, Unavailable
from aitm_core.local_checks.journal import Journal, _owned, _present
from aitm_core.local_checks.resolve import Difference
from aitm_core.local_checks.runner import Tools
from aitm_core.local_checks.verify import Assessment, Request, assess, check, inspect
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import OperationFact, Positive
from aitm_core.store.objects import GitCommandError


class Profile(OperationFact):
    selection: Selection
    cli: Path
    cli_digest: DIGEST
    home: Path
    actor: Positive
    item: Positive
    parent: tuple[Positive, Positive]
    target: tuple[Positive, Positive]
    dependent: tuple[Positive, Positive]
    acknowledgements: Path | None = None
    inspected: DIGEST | None = None
    identity: DIGEST | None = None
    core_unit: DIGEST | None = None
    tools: Tools | None = None
    journal: Path | None = None
    enrollment: Path | None = None


class Reviews(OperationFact):
    differences: tuple[Difference, ...]


def _unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def _load(path, model):
    if not path.is_absolute() or path.resolve(strict=True) != path:
        raise ValueError
    _owned(path)
    for parent in path.parents:
        if _present(parent / ".git") or (
            _present(parent / "HEAD") and _present(parent / "objects")
        ):
            raise ValueError
    raw = path.read_bytes()
    json.loads(raw, object_pairs_hook=_unique)
    return model.model_validate_json(raw)


@dataclass(frozen=True)
class _InstalledReader:
    profile: Profile

    def read(self):
        # observe() checks the installed package bytes before provider import.
        p = self.profile
        adapter = import_module("aitm_github.local_inputs")
        access = adapter.Access(
            p.cli,
            p.cli_digest,
            p.home,
            p.actor,
            p.selection.repository_id,
            p.item,
            adapter.Key(*p.parent),
            adapter.Key(*p.target),
            adapter.Key(*p.dependent),
        )
        return adapter.LocalGitHubReader(access).read()


def result(verdict):
    outcome = {
        "current": LocalOutcome.COMPLETED,
        "inspected": LocalOutcome.COMPLETED,
        "failed": LocalOutcome.REFUSED,
        "review-required": LocalOutcome.CONFLICT,
        "stale": LocalOutcome.CONFLICT,
        "unavailable": LocalOutcome.UNAVAILABLE,
    }[verdict.status]
    instructions = {
        "failed": "Inspect the failed check before selecting a new cycle.",
        "review-required": "Review each discrepancy separately.",
        "stale": "Inspect current records and review the changed inputs.",
        "unavailable": "Check the private profile, login and original journal. Do not recreate missing records.",
    }
    return CommandResult(
        operation_id=uuid4().hex,
        local=outcome,
        evidence=(
            f"local advisory {verdict.status}",
            *verdict.details,
            *(("replay",) if verdict.replay else ()),
        ),
        recovery=instructions.get(verdict.status),
    )


def _route(action, args, factory):
    number, *options = args
    keys = options[::2]
    required = (
        {"--profile"} if action == "inspect" else {"--profile", "--cycle", "--check"}
    )
    if len(options) != 2 * len(required) or set(keys) != required:
        raise ValueError
    values = dict(zip(keys, options[1::2], strict=True))
    p = _load(Path(values["--profile"]), Profile)
    s = p.selection
    if str(p.target[0]) != number or s.root != Path.cwd():
        raise ValueError
    reviews = (
        _load(p.acknowledgements, Reviews).differences if p.acknowledgements else ()
    )

    def reader():
        return factory(p)

    if action == "inspect":
        return inspect(s, reviews, reader)
    name = values["--check"]
    expected = {"identity": p.identity, "core-unit": p.core_unit}.get(name)
    if not (p.inspected and expected and p.journal and p.enrollment) or (
        name == "core-unit" and not p.tools
    ):
        raise ValueError
    req = Request(
        s,
        reviews,
        p.inspected,
        name,
        values["--cycle"],
        expected,
        p.tools,
        Journal(p.journal, p.enrollment, s.project),
    )
    if action == "check":
        return check(req, reader)
    return assess(req, None, reader)


def handle(path, arguments, *, reader_factory=None):
    try:
        return result(_route(path[1], arguments, reader_factory or _InstalledReader))
    except Conflict:
        return result(Assessment("stale"))
    except (
        OSError,
        ValueError,
        ImportError,
        GitCommandError,
        Unavailable,
        RecursionError,
        RuntimeError,
    ):
        return result(Assessment("unavailable"))
