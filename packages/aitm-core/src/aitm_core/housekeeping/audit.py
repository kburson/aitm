"""Read-only comparison of native authority and external closure signals."""

from aitm_core.machine.guards import GuardDecision
from aitm_core.services import ServicePorts

from .model import Delta, Result, Scope, Target
from .operations import Report


def audit(scope: Scope, ports: ServicePorts) -> Report:
    expected = scope.outcome not in ("open", "reopened")
    results = []
    for field in ("issue-closed", "board-terminal"):
        target = Target(scope.repo, scope.story, field)
        code = f"housekeeping.audit.{field}"
        try:
            if ports.housekeeping is None:
                raise ValueError("missing provider")
            obs = ports.housekeeping.observe(scope, target)
            if not obs.complete or not obs.version or type(obs.value) is not bool:
                raise ValueError("partial observation")
        except (ValueError, KeyError, OSError) as exc:
            results.append(
                Result(
                    GuardDecision(
                        "unavailable",
                        code,
                        f"{field} unavailable: {exc}. repair: restore provider access",
                    )
                )
            )
            continue
        decision = (
            GuardDecision("pass", code)
            if obs.value == expected
            else GuardDecision(
                "blocked",
                code,
                f"{field} expected {expected}, observed {obs.value}. repair: reconcile external status against native authority",
            )
        )
        results.append(Result(decision, (Delta(target, obs, expected),)))
    reader = getattr(ports.housekeeping, "drift_decisions", None)
    if callable(reader):
        results.extend(warnings(reader(scope)))
    return Report(tuple(results))


def warnings(rows):
    from .drift import compare

    for row in rows:
        status = compare(row.baseline, row.native, row.live)
        if status != "agreement":
            yield Result(
                GuardDecision(
                    "unavailable" if status == "unavailable" else "blocked",
                    "housekeeping.audit." + row.target.field,
                    row.warning(),
                )
            )
