"""Qualify branchless source from the owning installation's admitted refs."""

from aitm_core.config import PolicyUnavailable, resolve_policy
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.services import PolicyPreflight, preflight_policy
from aitm_core.store.fetch import Freshness, _direct_ref, _is_ancestor
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.validation import validate_history
from aitm_core.store.workspace import AuthorityUnavailable


def observe_deliverable_source(
    installation: Installation,
    source: SourceSnapshot,
    *,
    checked: PolicyPreflight | None = None,
) -> SourceSnapshot:
    """Use a fresh installed observation, with only local reads once it is pinned."""
    if checked is None:
        checked = preflight_policy(installation)
    repo, anchor = installation.repository, installation.store
    code_ref = installation.policy_ref(checked.views.local)
    planning = checked.views.planning
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.policy.writes_fenced
        or checked.views.code_freshness not in {Freshness.FRESH, Freshness.LOCAL_ONLY}
        or planning.ref != anchor.planning_ref
        or repo.ref != anchor.planning_ref
        or code_ref is None
        or _direct_ref(repo, code_ref) != checked.policy.revision
        or planning.observed_commit is None
        or _direct_ref(repo, anchor.planning_ref) != planning.observed_commit
    ):
        raise AuthorityUnavailable(
            "The installed deliverable source authority is stale."
        )
    try:
        policy = resolve_policy(installation, checked.views)
    except PolicyUnavailable as error:
        raise AuthorityUnavailable(
            "The committed deliverable policy is unavailable."
        ) from error
    if policy != checked.policy:
        raise AuthorityUnavailable("The committed deliverable policy changed.")
    qualified_anchor = anchor.model_copy(update={"code_default_ref": code_ref})
    history = validate_history(
        qualified_anchor, planning.observed_commit, repository=repo
    )
    if history.outcome != LocalOutcome.COMPLETED:
        raise AuthorityUnavailable(
            history.reason or "Deliverable planning history is unavailable."
        )
    if not any(
        _is_ancestor(repo, source.commit, revision) is True
        for revision in (checked.policy.revision, planning.observed_commit)
    ):
        raise AuthorityUnavailable(
            "The deliverable source is outside admitted history."
        )
    try:
        if (
            repo.resolve_commit_ref(source.commit) == source.commit
            and repo.read_tree(source.commit).tree == source.tree
        ):
            return source
    except GitCommandError as error:
        raise AuthorityUnavailable(
            "The deliverable source commit is unavailable."
        ) from error
    raise AuthorityUnavailable("The deliverable commit and tree disagree.")
