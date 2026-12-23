"""Local informed choice, separate from the host's protection receipt."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from pydantic import AwareDatetime, BaseModel, ConfigDict

from aitm_core.providers.githost import ProtectionRules, ProtectResult
from aitm_core.setup.doctor import protection_target, retain_protection
from aitm_core.setup.journal import state_directory
from aitm_core.store.gate import _atomic_write
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

REPAIR = "Planning protection pending. Check permissions and repair the local risk record before retrying."

_LOSS = {
    "deletion": "delete the branch",
    "non_fast_forward": "replace recorded history with a force push",
    "required_linear_history": "introduce merge commits that complicate recovery",
}


class _Choice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: int
    accepted: bool
    accepted_at: AwareDatetime
    store_uuid: str
    target: dict
    risk: dict
    warning_version: int


def path(context) -> Path:
    # A clone has one active route. Changing it must not resurrect old consent.
    return _location(context.repository)


def _location(repository):
    return state_directory(repository) / "protection/acceptance/current.json"


def revoke(context):
    revoke_repository(context.repository)


def revoke_repository(repository):
    STATE_FILESYSTEM.remove(_location(repository), missing_ok=True)


def _saved(context):
    try:
        return _Choice.model_validate_json(STATE_FILESYSTEM.read(path(context)))
    except FileNotFoundError:
        return None
    except ValueError:
        revoke(context)
        return None


def _inspect(context, host):
    target = protection_target(context)
    try:
        result = host.inspect_protection(target, ProtectionRules())
        if (
            isinstance(result, ProtectResult)
            and result.target == target
            and result.rules == ProtectionRules()
            and result.status != "applied"
        ):
            return ProtectResult.model_validate(result)
    except Exception:
        # Transport diagnostics can contain credentials.
        pass
    return None


def reconcile_scope(context, *, provider: str | None):
    """Retire out-of-scope consent before adopting policy or assessing a host."""
    if provider is None or context.store.planning_remote is None:
        revoke(context)
        return None
    saved = _saved(context)
    if saved and (
        saved.target != protection_target(context).model_dump(mode="json")
        or saved.store_uuid != context.store.store_uuid
        or saved.risk.get("provider") != provider
    ):
        revoke(context)
        return None
    return saved


def assess(context, host, *, provider, confirm=None, retain=False):
    """Return observations and whether this readiness facet remains pending."""
    saved = reconcile_scope(context, provider=provider)
    target = protection_target(context)
    route = target.model_dump(mode="json")
    store = context.store.store_uuid
    result = _inspect(context, host)
    if result is not None and retain:
        retain_protection(context, result)
    if result is None or result.limitation is None:
        protected = result is not None and result.status == "already-protected"
        if result and (protected or result.invalidate_acceptance):
            revoke(context)
            saved = None
        if protected:
            return ("Planning branch protection verified.", *result.evidence), False
        note = ("Previous acceptance is on file but cannot be used.",) if saved else ()
        return (
            "Planning protection could not be verified.",
            *note,
            *(result.instructions if result else ()),
        ), True

    gap = result.limitation
    if gap.provider != provider:
        revoke(context)
        return ("Planning protection provider changed.",), True
    choice = _Choice(
        version=1,
        accepted=True,
        accepted_at=datetime.now(UTC),
        store_uuid=store,
        target=route,
        risk=gap.model_dump(mode="json", exclude={"tip"}),
        warning_version=1,
    )
    if saved and (
        saved.accepted_at.utcoffset() != timedelta(0)
        or saved.accepted_at > choice.accepted_at
        or saved.model_copy(update={"accepted_at": choice.accepted_at}) != choice
    ):
        revoke(context)
        saved = None
    if gap.tip != context.repository.tip().revision:
        return ("Planning tip changed. Recheck protection.",), True
    label = f"{target.repository} {target.ref.name}"
    losses = " or ".join(_LOSS[k] for k in gap.missing)
    warning = (
        f"WARNING: {label} lacks protection. Someone with sufficient write access could {losses}. "
        "AITM’s local checks cannot stop changes made by other clients.",
        *result.instructions,
    )
    if not saved:
        if not confirm or confirm(label, warning) is not True:
            return (
                *warning,
                "Stop or configure protection and rerun setup. To accept, run aitm init --accept-planning-risk.",
            ), True
        if (
            _inspect(context, host) != result
            or gap.tip != context.repository.tip().revision
        ):
            return (*warning, "Inspection changed. No acceptance recorded."), True
        choice.accepted_at = datetime.now(UTC)
        _atomic_write(path(context), choice.model_dump(mode="json"))
    return (
        *warning,
        "Planning protection unavailable, risk accepted. Revoke with aitm init --revoke-planning-risk.",
    ), False
