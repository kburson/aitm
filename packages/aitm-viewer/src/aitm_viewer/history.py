"""Select only typed workflow observations from an admitted Core event stream."""

from datetime import datetime

from aitm_core.models.events import validate_envelope
from aitm_core.models.lifecycle import Graduation, StateChange


def events(raw: bytes | None, story: int, state: str) -> list[dict]:
    from .local import STATES

    visits = []
    previous = None
    if not raw:
        return []
    try:
        for seq, line in enumerate(raw.splitlines(keepends=True), 1):
            event = validate_envelope(line)
            if event.story != story or event.sequence != seq:
                return []
            if event.type == "core.story.graduated" and not visits:
                target = Graduation.model_validate(event.data).initial_state
                kind = "initial"
            elif event.type == "core.state.changed":
                change = StateChange.model_validate(event.data)
                if previous != change.from_state:
                    return []
                target = change.to_state
                kind = change.edge.kind
            elif event.type == "core.story.graduated":
                return []
            else:
                continue
            at = event.ts.replace("+00:00", "Z")
            if target.state_id not in STATES or (
                visits
                and datetime.fromisoformat(at)
                < datetime.fromisoformat(visits[-1]["at"])
            ):
                return []
            visits.append(dict(at=at, state=target.state_id, kind=kind))
            previous = target
    except ValueError:
        return []
    return visits if visits and visits[-1]["state"] == state else []
