"""Advisory checks require a fresh pair of complete observations at use."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from zipfile import BadZipFile

from aitm_core.cli.read_repository import ReadRepository
from aitm_core.store.objects import GitCommandError, GitRuntimeProfile

from .inputs import Conflict, Reader, Selection, Unavailable, observe
from .journal import Hold, Journal, Receipt, Stale
from .resolve import Difference, ReviewRequired, resolve
from .runner import Process, Tools, _preflight, run_check, specification, validate

type Factory = Callable[[], Reader]


@dataclass(frozen=True)
class Request:
    selection: Selection
    acknowledgements: tuple[Difference, ...]
    inspected: str
    check: str
    cycle: str
    expected: str
    tools: Tools | None
    journal: Journal


@dataclass(frozen=True)
class Assessment:
    status: str
    details: tuple[str, ...] = ()
    replay: bool = False


def _descendant(repo, base, tip):
    ok = repo.is_ancestor(base, tip)
    if ok is None:
        raise Unavailable("unknown ancestry")
    if not ok:
        raise Conflict("rewritten planning history")


def _pair(s, reader):
    profile = GitRuntimeProfile(
        environment={
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_ALLOW_PROTOCOL": "",
        }
    )
    repo = ReadRepository(s.root, "refs/heads/planning", profile=profile)

    def sample(source):
        if not callable(getattr(source, "read", None)):
            raise Unavailable("reader required")
        live = repo.require_direct_ref("refs/heads/planning")
        _descendant(repo, s.planning, live)
        return observe(replace(s, planning=live), source)

    first = reader()
    a = sample(first)
    second = reader()
    if second is first:
        raise Unavailable("single-use reader required")
    b = sample(second)
    if a.hosted is b.hosted:
        raise Unavailable("reused hosted observation")
    if a != b:
        raise Conflict("authority changed between reads")
    return repo, b


def _differences(rows):
    return tuple(f"{d.reason} [{d.fingerprint}]" for d in rows)


def inspect(
    selection: Selection, acknowledgements: tuple[Difference, ...], reader: Factory
) -> Assessment:
    _, obs = _pair(selection, reader)
    s, h = obs.selection, obs.hosted
    details = (
        f"build {s.build.manifest_digest}",
        f"trunk {s.trunk}",
        f"candidate {s.candidate} tree {s.tree}",
        f"planning {s.planning}",
        f"#{h.target.number} parent #{h.parent.number} blocks #{h.dependent.number}",
        f"acceptance {h.target.acceptance_digest}",
    )
    try:
        snapshot = resolve(obs, acknowledgements)
    except ReviewRequired as e:
        return Assessment("review-required", details + _differences(e.differences))
    return Assessment(
        "inspected",
        (
            *details,
            f"fingerprint {snapshot.fingerprint}",
            *_differences(snapshot.differences),
        ),
    )


def _current(req, reader):
    repo, obs = _pair(req.selection, reader)
    snapshot = resolve(obs, req.acknowledgements)
    if snapshot.fingerprint != req.inspected:
        raise Conflict("changed inspection")
    process = Process(obs.selection, req.tools, req.expected)
    if specification(snapshot, req.check, obs.selection, req.tools) != req.expected:
        raise Conflict("changed specification")
    return repo, snapshot, process


def _assess(req, receipt, reader):
    repo, snapshot, process = _current(req, reader)
    _preflight(snapshot, req.check, process)
    stored = req.journal.verify(snapshot, req.cycle, req.check, req.expected).receipt
    if receipt is not None and receipt != stored:
        raise Conflict("different receipt")
    validate(stored, req.cycle, req.check, req.expected)
    if not stored.execution:
        raise Hold("missing measurements")
    _descendant(repo, stored.execution.planning, snapshot.planning)
    return Assessment(
        "current" if stored.passed else "failed",
        (f"planning {snapshot.planning}", f"receipt {stored.evidence}"),
    )


def _guard(operation, *args):
    try:
        return operation(*args)
    except ReviewRequired as e:
        return Assessment("stale", _differences(e.differences))
    except (Conflict, Stale):
        return Assessment("stale")
    except (
        Hold,
        Unavailable,
        GitCommandError,
        OSError,
        ValueError,
        ImportError,
        BadZipFile,
    ):
        return Assessment("unavailable")


def assess(selection: Request, receipt: Receipt | None, reader: Factory) -> Assessment:
    """A supplied receipt must also match the read-only durable record."""
    return _guard(_assess, selection, receipt, reader)


def _check(req, reader):
    _, snapshot, process = _current(req, reader)
    result = run_check(snapshot, req.cycle, req.check, req.journal, process)
    # No publication or verdict reuse, including on same-cycle replay.
    verdict = assess(req, result.receipt, reader)
    return replace(
        verdict, replay=result.replay, details=(*verdict.details, "receipt retained")
    )


def check(selection: Request, reader: Factory) -> Assessment:
    return _guard(_check, selection, reader)
