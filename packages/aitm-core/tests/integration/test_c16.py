"""Shared installed CLI helper for legacy integration callers."""

import json
from pathlib import Path
from subprocess import run
from sys import executable

from tests.integration.test_c08 import topology as topology
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c11 import repository as repository

PLAN = ".aitm/stories/000/16/plan/current.md"


def cli(root, *args):
    result = run(
        (str(Path(executable).with_name("aitm")), "--json", *args),
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(result.stdout)


def test_installed_spike_pickup_with_hosted_code_and_planning(topology):
    from hashlib import sha256

    from aitm_core.documents import canonicalize
    from aitm_core.events import core_reducers, fold
    from aitm_core.models.binding import Binding
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.models.lifecycle import DocumentAcceptance
    from aitm_core.models.operations import story_event_path
    from aitm_core.relationships import EventContext
    from aitm_core.rules.trips import _append, current_attempt
    from aitm_core.services import preflight_policy
    from aitm_core.setup.init import _record_installation
    from aitm_core.setup.journal import state_directory
    from aitm_core.store.fetch import Freshness
    from tests.integration.test_c08 import (
        DEFAULT,
        PLANNING,
        PLANNING_REMOTE,
        commit_file,
        git,
    )
    from tests.integration.test_c22 import OWNER, STAMP
    from tests.integration.test_c28 import PROFILE
    from tests.support.c07 import WORKFLOW
    from tests.unit.test_c15 import graduated

    code = commit_file(topology.code, WORKFLOW, PROFILE)
    tree = git(topology.code, "rev-parse", "HEAD^{tree}")
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
    installation = topology.policy.installation
    policy = preflight_policy(installation).policy
    assert policy is not None and policy.revision == code
    repo = installation.repository
    state_directory(repo).mkdir(parents=True, exist_ok=True)
    _record_installation(installation, policy.revision)

    event = json.loads(graduated())
    event["data"].update(
        kind="spike",
        initial_state={
            "workflow_id": "project",
            "revision": sha256(PROFILE).hexdigest(),
            "state_id": "plan",
            "label": "Prepare work",
        },
    )
    original = json.dumps(event).encode() + b"\n"
    path = story_event_path(16)
    document = (
        "---\nschema: aitm.doc/v1\nstory: 16\nrole: plan\n"
        f"source: deliverable:{code}:{tree}\n---\nAccepted Spike plan\n"
    ).encode()
    identity = canonicalize(document, DocumentSchema())
    proof = DocumentAcceptance(
        role="plan",
        path=PLAN,
        canonical_version=identity.schema_version,
        canonical_digest=identity.canonical_sha256,
        raw_digest=identity.raw_sha256,
        policy_digest=policy.source.digest,
        source_planning_sha=topology.writer(),
        review_refs=("fixture-plan",),
        levels=("sar",),
        plan_generation=1,
    )
    retained = _append(
        EventContext("c16-spike-plan", OWNER, STAMP, policy.source.digest),
        fold([original], core_reducers()),
        original,
        [("core.doc.accepted", proof, "plan")],
    )
    commit_file(
        topology.planning, path, original + b"\n".join(retained.records) + b"\n"
    )
    topology.advance_planning(PLAN, document)
    assert preflight_policy(installation).outcome == "completed"

    root = topology.local
    branches = git(root, "for-each-ref", "--format=%(refname)", "refs/heads")
    checkout = git(root, "rev-parse", "HEAD")
    planning = cli(root, "bind", "16", "--session", "planner", "--path", PLAN)
    assert planning["local"] == "completed", planning["evidence"]
    first = Binding.model_validate_json(planning["evidence"][0])
    assert (
        preflight_policy(installation, cached=True).views.code_freshness
        == Freshness.STALE
    )
    obtained = cli(
        root,
        "bind",
        "16",
        "--deliverable",
        "--attempt",
        "spike-attempt",
        "--session",
        "author",
        "--session-namespace",
        "fixture",
        "--session-provider",
        "author-provider",
        "--commit",
        code,
        "--tree",
        tree,
        "--recover",
        first.identity,
        "--generation",
        str(first.generation),
    )
    assert obtained["local"] == "completed", obtained["evidence"]
    assert (
        obtained["publication"] == "not-applicable"
    )  # Binding returns the usable lease.
    holder = Binding.model_validate_json(obtained["evidence"][0])
    assert holder.generation == 2 and holder.branch is None
    credentials = (
        "--binding",
        holder.identity,
        "--generation",
        "2",
        "--session",
        holder.session,
    )
    before_jit = cli(root, "promote", "16", *credentials)
    assert before_jit["local"] == "refused", before_jit
    assert "deliverable-jit-unqualified" in before_jit["evidence"]
    jit = cli(
        root,
        "jit",
        "--story",
        "16",
        *credentials,
        "--attempt",
        holder.attempt,
        "--attempt-generation",
        "2",
        "--baseline",
        code,
        "--coverage",
        PLAN,
    )
    assert jit["local"] == "completed" and jit["publication"] == "verified", jit
    promoted = cli(root, "promote", "16", *credentials)
    assert promoted["local"] == "completed" and promoted["publication"] == "verified", (
        promoted
    )

    writer = topology.writer()
    assert git(root, "ls-remote", PLANNING_REMOTE, PLANNING).split()[0] == writer
    snapshot = repo.read_tree(writer)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    assert attempt.generation == attempt.started.generation == holder.generation
    assert len(attempt.clocks) == 1 and attempt.clocks[0].generation == 2
    assert attempt.source == holder.source
    assert git(root, "for-each-ref", "--format=%(refname)", "refs/heads") == branches
    assert git(root, "rev-parse", "HEAD") == checkout
