"""Ordered v1 state capabilities. Target is absent for read-only checks."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Check:
    key: str
    target: str | None = None

    @property
    def id(self) -> str:
        return f"core.closeout.{self.key}"


HOUSEKEEPING = (
    Check("verify-merged-revision"),
    Check("update-linked-pr", "linked-pr"),
    Check("verify-size"),
    Check("verify-estimate"),
    Check("update-actual", "actual"),
    Check("update-actual-coverage", "actual-coverage"),
    Check("update-disposition", "disposition"),
    Check("verify-agent-cost"),
    Check("update-cost", "cost"),
    Check("update-blocked", "blocked"),
    Check("verify-retrospective"),
    Check("verify-signoff"),
    Check("verify-child-housekeeping"),
    Check("verify-readback"),
)
CHECKS = {check.id: check for check in HOUSEKEEPING}
READBACK = HOUSEKEEPING[-1].id
