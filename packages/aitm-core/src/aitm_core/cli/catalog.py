"""The fixed Core CLI routes and their owning modules."""

from collections.abc import Iterator, Mapping
from functools import cache
from types import MappingProxyType

LOCAL_MODULE = "aitm_core.cli.local_checks"
MANAGED_MODULE = "aitm_core.cli.managed_lifecycle"

_FIXED_ROUTES = MappingProxyType(
    {
        ("local", "inspect"): LOCAL_MODULE,
        ("local", "check"): LOCAL_MODULE,
        ("local", "verify"): LOCAL_MODULE,
        ("managed",): MANAGED_MODULE,
        ("metrics",): "aitm_core.cli.metrics",
        ("init",): "aitm_core.cli.setup",
        ("doctor",): "aitm_core.cli.doctor",
        ("planning", "validate"): "aitm_core.cli.planning",
        ("planning", "repair"): "aitm_core.cli.planning",
        ("index", "rebuild"): "aitm_core.cli.read",
        ("show",): "aitm_core.cli.read",
        ("list",): "aitm_core.cli.read",
        ("search",): "aitm_core.cli.read",
        ("explain",): "aitm_core.cli.read",
        ("reconcile-housekeeping",): "aitm_core.cli.read",
        ("idea", "add"): "aitm_core.cli.drafts",
        ("idea", "open"): "aitm_core.cli.drafts",
        ("idea", "list"): "aitm_core.cli.drafts",
        ("draft", "new"): "aitm_core.cli.drafts",
        ("draft", "list"): "aitm_core.cli.drafts",
        ("draft", "open"): "aitm_core.cli.drafts",
        ("draft", "discard"): "aitm_core.cli.drafts",
        ("graduate",): "aitm_core.cli.stories",
        ("graduate", "resume"): "aitm_core.cli.stories",
        ("decompose",): "aitm_core.cli.decompose",
        ("decompose", "reconcile"): "aitm_core.cli.decompose",
        ("describe",): "aitm_core.cli.describe",
        ("link",): "aitm_core.cli.stories",
        ("discuss",): "aitm_core.cli.read",
        ("bind",): "aitm_core.cli.bind",
        ("unbind",): "aitm_core.cli.sync",
        ("sync",): "aitm_core.cli.sync",
        ("actions", "retry"): "aitm_core.cli.actions",
        ("attempt", "reconcile"): "aitm_core.cli.plan",
        ("estimate",): "aitm_core.cli.plan",
        ("jit",): "aitm_core.cli.plan",
        ("split",): "aitm_core.cli.split",
        ("promote",): "aitm_core.cli.lifecycle",
        ("demote",): "aitm_core.cli.lifecycle",
        ("abandon",): "aitm_core.cli.dispositions",
        ("supersede",): "aitm_core.cli.dispositions",
        ("duplicate",): "aitm_core.cli.dispositions",
        ("design", "exempt"): "aitm_core.cli.plan",
        ("design", "accept"): "aitm_core.cli.design",
        ("plan", "accept"): "aitm_core.cli.plan",
        ("review", "open"): "aitm_core.cli.review_turns",
        ("review", "turn"): "aitm_core.cli.review_turns",
        ("review", "complete"): "aitm_core.cli.review_turns",
        ("review", "import"): "aitm_core.cli.review_import",
        ("test", "prepare"): "aitm_core.cli.test_prepare",
        ("test",): "aitm_core.cli.test",
        ("review", "pass"): "aitm_core.cli.review_source",
        ("review", "changes"): "aitm_core.cli.review_source",
        ("deliverable", "add"): "aitm_core.cli.deliverables",
        ("deliverable", "validate"): "aitm_core.cli.deliverables",
        ("deliver",): "aitm_core.cli.deliver",
        ("signoff",): "aitm_core.cli.evidence",
        ("evidence", "delivery-source"): "aitm_core.cli.delivery_source",
        ("evidence", "reconcile"): "aitm_core.cli.evidence",
        ("reopen",): "aitm_core.cli.evidence",
        ("expand",): "aitm_core.cli.expand",
        ("trip", "decide"): "aitm_core.cli.trips",
        ("pivot",): "aitm_core.cli.pivot",
        ("migrate", "v0"): "aitm_core.cli.migrate",
    }
)


@cache
def _registered_routes() -> Mapping[tuple[str, ...], str]:
    from .managed_catalog import MANAGED_COMMANDS

    return MappingProxyType(
        {**_FIXED_ROUTES, **dict.fromkeys(MANAGED_COMMANDS, MANAGED_MODULE)}
    )


class _Routes(Mapping[tuple[str, ...], str]):
    """Expose the fixed route map without loading command models at import."""

    def __getitem__(self, route: tuple[str, ...]) -> str:
        return _registered_routes()[route]

    def __iter__(self) -> Iterator[tuple[str, ...]]:
        return iter(_registered_routes())

    def __len__(self) -> int:
        return len(_registered_routes())


ROUTES: Mapping[tuple[str, ...], str] = _Routes()


def read_routes(arguments: list[str]) -> Mapping[tuple[str, ...], str] | None:
    """Select only unambiguous read prefixes. Leave root options to Typer."""
    if arguments[:1] == ["--json"]:
        arguments = arguments[1:]
    if not arguments or arguments[0] not in {"show", "list", "explain"}:
        return None
    return _FIXED_ROUTES
