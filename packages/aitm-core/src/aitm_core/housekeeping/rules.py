"""Derive expected values independently of provider observations and writes."""

from datetime import date
from math import isfinite

from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.machine.housekeeping import CHECKS

from . import cost, graph, timing
from .model import Delta, Facts, Result, Target


def fields(identifier, accepted, updated):
    check = CHECKS[identifier]
    if check.key == "verify-readback":
        names = tuple(dict.fromkeys((*accepted["readback"], *updated)))
        if not names:
            raise ValueError("empty readback scope")
        return names
    return (
        check.target or check.key.removeprefix("verify-").removesuffix("-revision"),
    )


def targets(scope, accepted, names):
    for name in names:
        stories = (scope.story,)
        if name == "blocked":
            stories = tuple(graph.blockers(accepted["dependencies"]))
            if scope.story not in stories:
                raise ValueError("missing dependency subject")
        for story in stories:
            yield Target(scope.repo, story, name)
        if (
            name == "linked-pr"
            and scope.kind == "epic"
            and len(accepted["ledger"])
            > accepted.get("native-limit", len(accepted["ledger"]))
        ):
            for child, _ in accepted["child-links"]:
                if child == scope.story or child not in accepted["children"]:
                    raise ValueError("foreign child link")
                yield Target(scope.repo, child, "child-links")


def _expected(facts, target, actual, reason):
    s, b = facts.scope, facts.accepted
    name = target.field
    if name == "child-links":
        return dict(b[name])[target.story]
    if name in ("merged", "linked-pr"):
        entries = b["ledger"]
        if not entries and not (
            b.get("pr-free")
            and (s.mode == "local" or b.get("pr-free-authority") == s.repo)
        ):
            raise ValueError("approved PR-free disposition required")
        ids = tuple(sorted(row[1] for row in entries))
        if len(set(ids)) != len(entries):
            raise ValueError("duplicate PR")
        for repo, number, branch, revision in entries:
            if (
                repo != s.repo
                or not branch
                or type(number) is not int
                or number < 1
                or not revision
                or (s.kind != "epic" and revision != s.revision)
            ):
                raise ValueError("foreign or stale delivery")
        if name == "merged":
            return tuple((*entry, True) for entry in entries)
        if b.get("linked-pr", ids) != ids:
            raise ValueError("ledger differs from expected links")
        cap = b.get("native-limit")
        if s.kind == "epic" and cap and len(ids) > cap:
            if (
                len(actual) != cap
                or len(set(actual)) != cap
                or not set(actual) < set(ids)
                or len(dict(b["child-links"])) != len(b["child-links"])
                or tuple(sorted(pr for _, links in b["child-links"] for pr in links))
                != ids
            ):
                raise ValueError("repair native overflow child attribution separately")
            return actual
        if not set(actual) <= set(ids):
            raise ValueError("reconcile unrelated native links manually")
        return ids
    if name == "size":
        if b[name] not in b["sizes"]:
            raise ValueError("size outside profile")
    elif name == "estimate":
        hours, unit, scope, basis, revision = b[name]
        if (
            type(hours) not in (float, int)
            or not isfinite(hours)
            or hours <= 0
            or unit != "agent-hours"
            or not scope
            or basis not in ("effort", "clock", "delivery")
            or not revision
        ):
            raise ValueError("unsupported estimate")
    elif name in ("actual", "actual-coverage"):
        return timing.measure(s, b["timing"], reason)[name == "actual-coverage"]
    elif name == "disposition":
        values = [v for k, v in b["options"] if k == s.outcome]
        if len(values) != 1 or not values[0]:
            raise ValueError("ambiguous outcome mapping")
        return values[0]
    elif name == "agent-cost":
        return cost.table(s, b[name], reason)
    elif name == "cost":
        return cost.amount(s, b["series"], b["charges"], reason)
    elif name == "blocked":
        return graph.blockers(b["dependencies"])[target.story]
    elif name == "retrospective":
        stamp, cycle, outcome, *sections = b[name]
        date.fromisoformat(stamp)
        if (
            (cycle, outcome) != (s.cycle, s.outcome)
            or len(sections) != 3
            or not all(v.strip() for v in sections)
        ):
            raise ValueError("dated outcome, evidence, gaps and lessons required")
    elif name == "signoff":
        session = b["closure-session"]
        if not isinstance(session, str) or not session.strip():
            raise ValueError("missing closure session")
        return (session, s.story, s.cycle, s.revision, s.evidence)
    elif name == "child-housekeeping":
        graph.children(s, b["children"], b["child-proofs"], actual)
        return actual
    else:
        raise ValueError("unsupported field")
    return b[name]


def identical(expected, actual):
    if type(expected) is not type(actual):
        return False
    if isinstance(expected, tuple):
        return len(expected) == len(actual) and all(
            identical(x, y) for x, y in zip(expected, actual)
        )
    return expected == actual


def evaluate(call: GuardCall, facts: Facts) -> Result:
    identifier = call.identifier
    check = CHECKS[identifier]
    comparisons = []
    proposals = []
    field = check.key
    reasons = []
    ready = False

    def result(status, detail):
        message = f"{identifier} {call.phase} {field} expected accepted evidence, observed {detail}. repair: reconcile {field} and retry"
        return Result(
            GuardDecision(status, identifier, message if status != "pass" else None),
            tuple(comparisons),
            tuple(proposals) if ready else (),
            (facts.scope.evidence,),
            ", ".join(reasons) or None,
            bool(reasons),
        )

    try:
        names = fields(identifier, facts.accepted, facts.updated)
        for target in targets(facts.scope, facts.accepted, names):
            field = target.field
            obs = facts.observations[target]
            if not obs.complete or not obs.version:
                return result("unavailable", "incomplete observation")
            reason = dict(facts.accepted.get("exceptions", ())).get(field)
            if reason:
                reasons.append(reason)
            expected = _expected(facts, target, obs.value, reason)
            delta = Delta(target, obs, expected)
            comparisons.append(delta)
            if not identical(expected, obs.value):
                if check.target is None or target.field != check.target:
                    return result("blocked", f"{obs.value!r}, expected {expected!r}")
                proposals.append(delta)
    except KeyError as exc:
        return result("unavailable", f"missing {exc}")
    except (ValueError, TypeError, IndexError, AttributeError, ArithmeticError) as exc:
        return result("blocked", str(exc))
    ready = True
    if proposals:
        return result(
            "blocked",
            f"{proposals[0].prior.value!r}, expected {proposals[0].desired!r}",
        )
    return result("pass", "matched")
