"""Adapt independently pinned evidence to the Core C95 selector port."""

import os
from pathlib import Path

from aitm_core.models.selection import SelectionRequest, SelectorProof

from .selection import select


def choose(request: SelectionRequest) -> SelectorProof:
    digest = request.digest
    location = os.getenv("AITM_TIA_EVIDENCE")
    pin = os.getenv("AITM_TIA_SHA256")
    if not location or not pin or not Path(location).is_absolute():
        return SelectorProof(
            request=digest, outcome="unavailable", reason="Missing pinned TIA input."
        )
    try:
        data = Path(location).read_bytes()
    except OSError:
        return SelectorProof(
            request=digest, outcome="unavailable", reason="Cannot read TIA input."
        )
    decision = select(data, pin)

    def baseline(reason):
        return SelectorProof(
            request=digest, outcome="baseline", reason=f"{reason} ({decision.digest})"
        )

    if decision.mode == "full":
        return baseline(decision.reason)
    if (decision.request, decision.base, decision.tree) != (
        digest,
        request.base.tree,
        request.manifest.source.tree,
    ):
        return baseline("Evidence does not match capture")
    captured = {row.path for row in request.manifest.entries}
    for item in decision.obligations:
        path, *nodes = item.split("::")
        if (
            path not in captured
            or not path.endswith(".py")
            or path.startswith(("-", "@"))
            or not all(part.strip() for part in nodes)
        ):
            return baseline("Unsupported Core obligation")
    return SelectorProof(
        request=digest,
        outcome="selected",
        obligations=decision.obligations,
        reason=f"{decision.reason} ({decision.digest})",
    )
