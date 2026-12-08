"""Load ordered workflow profiles from the Git snapshot admitted by C07."""

from hashlib import sha256

import pytest

from aitm_core.config import PolicyUnavailable, resolve_policy
from aitm_core.machine.profile import ProfileUnavailable, load_profile
from aitm_core.models.common import RefObservation, RefreshResult
from aitm_core.store.objects import Repository
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, installation, settings_at
from tests.support.pickup import no_processes as no_processes
from tests.support.pinned_policy import commit_policy
from tests.support.pinned_policy import policy_repository as policy_repository
from tests.support.store_git_facts import git_facts as git_facts


def workflow_document(profile_id, states):
    terminal = states[-1]
    header = f"""\
schema = "aitm.workflow/v1"
id = "{profile_id}"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "{terminal}"
non_delivery = "{terminal}"
reopen_design = "design"
reopen_plan = "plan"

[recovery]
design_rework = "design"
implementation_rework = "dev"
trip = "plan"
scope_pivot = "plan"
"""
    entries = [
        f"""
[[states]]
id = "{state}"
label = "{state.title()}"
onEnter = []
action = []
onExit = []
"""
        for state in states
    ]
    return (header + "".join(entries)).encode()


def observation(revision):
    return RefreshResult(local=RefObservation(ref=DEFAULT, observed_commit=revision))


def test_profiles_follow_literal_default_history_from_a_story_worktree(
    policy_repository, git_facts
):
    facts, genesis = policy_repository
    settings = settings_at(genesis)
    original = workflow_document(
        "delivery", ("backlog", "design", "plan", "dev", "review", "done")
    )
    original_commit = commit_policy(facts, settings, WORKFLOW, original)

    story_ref = "refs/heads/story"
    facts.refs[story_ref] = facts.refs[DEFAULT]
    story = git_facts.link(facts, "story", story_ref)
    story_path = ".aitm/workflows/story.toml"
    story_workflow = workflow_document(
        "story", ("design", "plan", "dev", "review", "story-done")
    )
    changed_settings = settings.replace(WORKFLOW, story_path)
    story_files = {
        ".aitm.toml": changed_settings.encode(),
        WORKFLOW: story_workflow,
        story_path: story_workflow,
    }
    for name, raw in story_files.items():
        path = story.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    story_snapshot = story.seed(story.tip_at(story.head), story_files, "Story policy")
    story.refs[story_ref] = story_commit = story_snapshot.revision
    anchor = installation(Repository(story.root, PLANNING), genesis)
    assert story.common == facts.common and story.root != facts.root

    revised_path = ".aitm/workflows/revised.toml"
    revised = workflow_document(
        "revised-delivery", ("design", "plan", "park", "dev", "review", "closed")
    )
    revised_commit = commit_policy(
        facts, settings.replace(WORKFLOW, revised_path), revised_path, revised
    )

    for revision, path, revision_bytes, profile_id, state_ids in (
        (
            original_commit,
            WORKFLOW,
            original,
            "delivery",
            ("backlog", "design", "plan", "dev", "review", "done"),
        ),
        (
            revised_commit,
            revised_path,
            revised,
            "revised-delivery",
            ("design", "plan", "park", "dev", "review", "closed"),
        ),
    ):
        loaded = load_profile(resolve_policy(anchor, observation(revision)))
        assert loaded.id == profile_id
        assert tuple(state.id for state in loaded.states) == state_ids
        assert loaded.lifecycle.terminal == state_ids[-1]
        assert loaded.source.path == path
        assert loaded.source.revision == revision
        assert loaded.source.tree == facts.commits[revision].tree
        assert loaded.source.digest == sha256(revision_bytes).hexdigest()

    with pytest.raises(PolicyUnavailable, match="anchored code-default history"):
        resolve_policy(anchor, observation(story_commit))


@pytest.mark.parametrize("defect", ["duplicate-state", "unsupported-version"])
def test_invalid_workflow_is_refused_after_c07_resolves_its_committed_bytes(
    policy_repository, defect
):
    facts, genesis = policy_repository
    states = ("design", "plan", "dev", "review", "done")
    if defect == "duplicate-state":
        states = ("design", *states)
    workflow = workflow_document("delivery", states)
    if defect == "unsupported-version":
        workflow = workflow.replace(b"aitm.workflow/v1", b"aitm.workflow/v9")
    revision = commit_policy(facts, settings_at(genesis), WORKFLOW, workflow)
    anchor = installation(Repository(facts.root, PLANNING), genesis)

    pinned = resolve_policy(anchor, observation(revision))
    with pytest.raises(ProfileUnavailable) as failure:
        load_profile(pinned)
    assert WORKFLOW in str(failure.value)
