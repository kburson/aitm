"""Resolve selected obligations using an enabled exact policy and capture."""

from functools import partial
from shlex import join, split

from aitm_core.config import PolicySnapshot
from aitm_core.ext.registry import Registry, RegistryStatus
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.selection import (
    SelectionDecision,
    SelectionRequest,
    SelectorProof,
)


def _selected_command(
    command: str, obligations: tuple[str, ...], paths: set[str]
) -> str:
    if not obligations or len(set(obligations)) != len(obligations):
        raise ValueError("Selector obligations must be nonempty and unique.")
    for obligation in obligations:
        file, separator, node = obligation.partition("::")
        if (
            file not in paths
            or not file.endswith(".py")
            or any(ord(character) < 32 for character in obligation)
            or (separator and (not node or any(not part for part in node.split("::"))))
        ):
            raise ValueError(
                "A selector obligation is not an exact captured test path or node."
            )
    args = split(command)
    if len(args) < 3 or args[:2] != ["uv", "run"] or args[2].startswith("-"):
        raise ValueError("Selection requires a managed verification command.")
    return join((*args, *(("--",) if "--" not in args[2:] else ()), *obligations))


def resolve_test_selection(
    request: SelectionRequest, policy: PolicySnapshot, registry: Registry | None
) -> SelectionDecision:
    """Apply fallback only to unavailable selection after checking proof identity."""
    manifest = request.manifest
    request_digest = request.digest
    test = policy.config.test
    config = test.selection
    result = partial(
        SelectionDecision,
        base=request.base,
        request_digest=request_digest,
        capture_manifest=manifest.digest,
        policy_digest=manifest.policy_digest,
        strategy=config.strategy if config else None,
        provider=None,
        provider_version=None,
        fallback=False,
        obligations=(),
        command=None,
    )
    if (
        manifest.policy != SourceSnapshot(commit=policy.revision, tree=policy.tree)
        or manifest.policy_digest != policy.source.digest
    ):
        return result(
            mode="failed", reason="The selection request uses a stale test policy."
        )
    if config is None:
        return result(
            mode="baseline", command=test.command, reason="Baseline test policy."
        )

    def unavailable(reason: str) -> SelectionDecision:
        if config.on_unavailable == "baseline":
            return result(
                mode="baseline", command=test.command, fallback=True, reason=reason
            )
        return result(mode="hold", reason=reason)

    if config.strategy not in policy.config.extensions.enabled:
        return unavailable("The committed selection extension is disabled.")
    if registry is None:
        return unavailable("The committed selection registry is unavailable.")
    resolved = registry.extension_status(config.strategy)
    extension = resolved.registration
    if resolved.status is not RegistryStatus.ENABLED or extension is None:
        return unavailable(resolved.reason or "The committed selector is unavailable.")
    selector = extension.test_selector
    if selector is None or selector.version != 1:
        return unavailable(
            "The committed extension has no compatible test-selector port."
        )
    result = partial(result, provider=selector.id, provider_version=extension.version)
    try:
        proof = selector.select(request)
    except Exception as error:
        return result(
            mode="failed", reason=f"Test selector failed: {type(error).__name__}."
        )
    if not isinstance(proof, SelectorProof):
        return result(mode="failed", reason="The selector returned an invalid proof.")
    try:
        proof = SelectorProof.model_validate(proof)
    except ValueError:
        return result(mode="failed", reason="The selector returned an invalid proof.")
    if proof.request != request_digest:
        return result(
            mode="failed", reason="Selector proof is unavailable for the exact request."
        )
    if proof.outcome != "selected" and proof.obligations:
        return result(
            mode="failed", reason="Selector proof carries unexpected obligations."
        )
    if proof.outcome == "unavailable":
        return unavailable(proof.reason)
    if proof.outcome == "baseline":
        return result(mode="baseline", command=test.command, reason=proof.reason)
    if proof.outcome == "failed":
        return result(mode="failed", reason=proof.reason)
    try:
        command = _selected_command(
            test.command, proof.obligations, {row.path for row in manifest.entries}
        )
    except ValueError as error:
        return result(mode="failed", reason=str(error))
    return result(
        mode="selected",
        command=command,
        reason=proof.reason,
        obligations=proof.obligations,
    )
