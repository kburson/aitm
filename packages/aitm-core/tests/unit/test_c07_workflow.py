"""Resolve effective policy through the installed service with seeded Git facts."""

from dataclasses import replace

import pytest

from aitm_core.config import PolicyUnavailable
from aitm_core.models.common import RefObservation, RefreshResult
from aitm_core.services import policy
from aitm_core.store.objects import Repository
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    WORKFLOW_BYTES,
    installation,
    settings_at,
    updated_effective_settings,
)
from tests.support.pickup import no_processes as no_processes
from tests.support.pinned_policy import commit_policy as seed_policy
from tests.support.pinned_policy import policy_repository as policy_repository
from tests.support.store_git_facts import git_facts as git_facts

STORY = "refs/heads/story"


@pytest.fixture
def setup(policy_repository):
    facts, genesis = policy_repository
    repository = Repository(facts.root, PLANNING)
    return facts, installation(repository, genesis), settings_at(genesis)


def commit_policy(facts, settings, workflow=WORKFLOW_BYTES):
    revision = seed_policy(facts, settings, WORKFLOW, workflow)
    return RefreshResult(local=RefObservation(ref=DEFAULT, observed_commit=revision))


def test_policy_authority(setup):
    facts, anchor, settings = setup
    old = commit_policy(facts, settings)
    pinned = policy(anchor, old)
    changed = updated_effective_settings(settings)
    facts.refs[STORY] = facts.refs[DEFAULT]
    facts.head = STORY
    commit_policy(facts, changed, b"story workflow")
    assert policy(anchor, old) == pinned
    assert pinned.config.test.command == "uv run pytest"
    assert pinned.workflow.content == b"id = 'fixture-workflow'\n"
    facts.head = DEFAULT
    new = commit_policy(facts, changed, b"new committed workflow")
    latest = policy(anchor, new)
    assert latest.revision == new.local.observed_commit
    assert latest.config.test.command == "false"
    assert latest.workflow.content == b"new committed workflow"
    assert policy(anchor, old) == pinned


def test_only_validated_local_observation_can_select_policy(setup):
    facts, installation, settings = setup
    accepted = commit_policy(facts, settings)
    pinned = policy(installation, accepted)
    facts.refs[STORY] = facts.refs[DEFAULT]
    facts.head = STORY
    replacement = commit_policy(facts, settings.replace("uv run pytest", "false"))
    candidate = RefObservation(
        ref="refs/candidates/default",
        remote="origin",
        observed_commit=replacement.local.observed_commit,
    )
    assert (
        policy(installation, accepted.model_copy(update={"candidate": candidate}))
        == pinned
    )
    with pytest.raises(PolicyUnavailable, match="anchored code-default history"):
        policy(installation, replacement)


def test_separate_hosted_routes_never_follow_githost_provider(setup):
    facts, anchor, settings = setup
    anchor = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": "shared"}),
        code_remote="origin",
        code_remote_ref=DEFAULT,
    )
    settings = (
        settings.replace("[store]", '[store]\nremote = "shared"')
        .replace('trunk = "trunk"', 'trunk = "origin/trunk"')
        .replace('githost = "none"', 'githost = "github"')
    )
    accepted = commit_policy(facts, settings)
    with pytest.raises(PolicyUnavailable, match="anchored"):
        policy(anchor, accepted)
    assert anchor.validated_code_ref is not None
    facts.refs[anchor.validated_code_ref] = accepted.local.observed_commit
    accepted = RefreshResult(
        local=accepted.local.model_copy(update={"remote": "origin"})
    )
    resolved = policy(anchor, accepted)
    assert not resolved.writes_fenced
    assert resolved.routing.store.planning_remote == "shared"
    assert resolved.routing.trunk == "origin/trunk"
    facts.head = "refs/heads/remote-candidate"
    facts.refs[facts.head] = facts.refs[DEFAULT]
    candidate = commit_policy(
        facts, settings.replace('remote = "shared"', 'remote = "origin"')
    )
    observed = RefreshResult(
        local=candidate.local.model_copy(update={"remote": "origin"})
    )
    with pytest.raises(PolicyUnavailable, match="anchored code-default history"):
        policy(anchor, observed)
    facts.refs[anchor.validated_code_ref] = candidate.local.observed_commit
    changed = policy(anchor, observed)
    assert facts.refs[DEFAULT] == accepted.local.observed_commit
    assert policy(anchor, accepted) == resolved
    assert changed.writes_fenced
    assert changed.routing.store.planning_remote == "shared"


def test_workflow_symlink_cannot_substitute_a_path(setup):
    facts, anchor, settings = setup
    commit_policy(facts, settings)
    prior = facts.tip_at(DEFAULT)
    link = facts.seed(
        prior, {WORKFLOW: b"../../story.toml"}, "Replace workflow with symlink"
    )
    facts.modes[link.tree, WORKFLOW] = "120000"
    facts.refs[DEFAULT] = link.revision
    local = RefObservation(ref=DEFAULT, observed_commit=link.revision)
    with pytest.raises(PolicyUnavailable, match="regular file"):
        policy(anchor, RefreshResult(local=local))
