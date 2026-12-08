"""Seed exact code revisions for committed policy and profile tests."""

import pytest

from tests.support.c07 import DEFAULT


@pytest.fixture
def policy_repository(git_facts):
    facts = git_facts.create("default")
    genesis = facts.seed(None, {}, "Fixture root").revision
    facts.refs[DEFAULT] = genesis
    return facts, genesis


def commit_policy(facts, settings, workflow_path, workflow):
    commit = facts.seed(
        facts.tip_at(facts.head),
        {".aitm.toml": settings.encode(), workflow_path: workflow},
        "Commit workflow policy",
    )
    facts.refs[facts.head] = commit.revision
    return commit.revision
