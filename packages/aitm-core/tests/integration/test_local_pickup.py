"""Native C16 pickup fixture with one isolated accepted-Plan starting state."""

from dataclasses import dataclass
from json import dumps, loads
from pathlib import Path
from subprocess import run
from sys import executable

import pytest

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.machine.profile import load_profile
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import validate_envelope
from aitm_core.models.lifecycle import DocumentAcceptance, WorkflowObservation
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from aitm_core.store.remote import read_enumerated_direct_ref
from tests.integration.test_c08 import git, identify
from tests.integration.test_c11 import policy_inputs
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.unit.test_c15 import graduated

STORY = 16
PLAN = ".aitm/stories/000/16/plan/accepted.md"
JOURNAL = story_event_path(STORY)
BRANCH = "refs/heads/local-pickup"
PICKUP = "core.plan.pickup-basis-current"
BINDING = "core.dev.binding-ready"
PREPARE = "core.dev.prepare-binding"
EXECUTABLE = Path(executable).with_name("aitm")


def cli(root, *args):
    process = run(
        (EXECUTABLE, "--json", *map(str, args)),
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return loads(process.stdout), process.returncode


def completed(root, *args):
    payload, exit_code = cli(root, *args)
    assert payload["local"] == "completed" and exit_code == 0, payload
    return payload


@dataclass(frozen=True)
class PickupCase:
    repo: Repository
    lease: Binding
    anchor: Path
    descriptor: Path

    @property
    def scope(self):
        lease = self.lease
        return (
            "--binding",
            lease.identity,
            "--generation",
            lease.generation,
            "--session",
            lease.session,
        )

    def explain(self):
        return cli(
            self.repo.root,
            "explain",
            STORY,
            "--anchor",
            self.anchor,
            "--installation",
            self.descriptor,
        )

    def promote(self):
        return cli(self.repo.root, "promote", STORY, "--target", "dev", *self.scope)


def setup_pickup(tmp_path, profile):
    class Inputs:
        def mktemp(self, name):
            path = tmp_path / name
            path.mkdir()
            return path

    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "trunk")
    identify(root)
    git(root, "commit", "--allow-empty", "-qm", "Isolated code root")
    options = policy_inputs.__wrapped__(Inputs())
    Path(options[-1]).write_bytes(profile)
    init = ("init", "--local", "--default-branch", "trunk", *options)
    proposal, proposal_exit = cli(root, *init)
    assert (proposal["local"], proposal["publication"]) == ("completed", "pending")
    assert proposal_exit != 0 and "committed-bootstrap-policy" in proposal["pending"]
    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Commit proposed local policy and workflow")
    assert completed(root, *init)["publication"] == "not-applicable"
    config = root / ".aitm.toml"
    raw = config.read_bytes()
    assert b'mode = "advisory"' in raw
    config.write_bytes(raw.replace(b'mode = "advisory"', b'mode = "enforce"'))
    git(root, "commit", "-qam", "Select enforce mode for the fixture")

    installation, _ = _active_installation(Repository(root, "refs/heads/pickup-probe"))
    repo = installation.repository
    observed = preflight_policy(installation)
    policy = observed.policy
    assert policy is not None and policy.config.enforcement.mode == "enforce"
    assert observed.views.code_freshness == "local-only"
    assert (
        installation.code_remote is None and installation.store.planning_remote is None
    )
    assert not git(root, "remote")
    descriptor = state_directory(repo) / "installation.json"
    anchor = tmp_path / "anchor.json"
    anchor.write_text(dumps(loads(descriptor.read_bytes())["anchor"]))
    workflow = load_profile(policy)
    plan_state = next(state for state in workflow.states if state.id == "plan")
    source = SourceSnapshot(commit=policy.revision, tree=policy.tree)
    row = loads(graduated())
    row["data"].update(
        issue=f"local-{STORY}",
        initial_state=WorkflowObservation(
            workflow_id=workflow.id,
            revision=policy.workflow.digest,
            state_id=plan_state.id,
            label=plan_state.label,
        ).model_dump(mode="json"),
        delivery_target={
            "repository": installation.code_repository,
            "ref": "refs/heads/trunk",
        },
    )
    initial = dumps(row).encode() + b"\n"
    document = (
        f"---\nschema: aitm.doc/v1\nstory: {STORY}\nrole: plan\n"
        f"source: source:{source.commit}:{source.tree}\n---\nLocal Plan pickup\n"
    ).encode()
    pinned = canonicalize(document, DocumentSchema())
    before = repo.tip()
    accepted = DocumentAcceptance(
        role="plan",
        path=PLAN,
        canonical_version=pinned.schema_version,
        canonical_digest=pinned.canonical_sha256,
        raw_digest=pinned.raw_sha256,
        policy_digest=policy.source.digest,
        source_planning_sha=before.revision,
        review_refs=("fixture-isolated-accepted-plan",),
        levels=("sar",),
        plan_generation=1,
    )
    records = _append(
        EventContext("pickup-fixture", OWNER, STAMP, policy.source.digest),
        fold([initial], core_reducers()),
        initial,
        [("core.doc.accepted", accepted, "accepted")],
    )
    journal = initial + b"\n".join(records.records) + b"\n"
    seeded = repo.create_commit(
        before, {JOURNAL: journal, PLAN: document}, "Isolate accepted Plan"
    )
    assert repo.compare_and_swap(seeded.revision, before.revision)
    path = root / PLAN
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(document)
    response = completed(
        root,
        "bind",
        STORY,
        "--implementation",
        "--attempt",
        "pickup-attempt",
        "--session",
        "author",
        "--session-namespace",
        "fixture",
        "--session-provider",
        "author",
        "--branch",
        BRANCH,
        "--branch-mode",
        "create",
        "--commit",
        source.commit,
        "--tree",
        source.tree,
        "--path",
        PLAN,
    )
    lease = Binding.model_validate_json(response["evidence"][0])
    fixture = PickupCase(repo, lease, anchor, descriptor)
    completed(
        root,
        "jit",
        "--story",
        STORY,
        *fixture.scope,
        "--attempt",
        lease.attempt,
        "--attempt-generation",
        lease.generation,
        "--baseline",
        source.commit,
        "--coverage",
        PLAN,
    )
    retained = repo.read_blobs(repo.tip().tree, (JOURNAL,))[JOURNAL]
    state = fold(retained.splitlines(keepends=True), core_reducers())
    assert current_attempt(state) is None
    assert state.domains["lifecycle"].jit.outcome == "accepted"
    assert state.domains["lifecycle"].jit.baseline_snapshot == lease.source
    (holder,) = state.domains["evidence"].facts["core.session.started"]
    assert holder.payload.implementation.source == lease.source
    assert (
        holder.payload.binding,
        holder.payload.generation,
        holder.payload.worktree,
    ) == (
        lease.identity,
        lease.generation,
        lease.worktree,
    )
    assert (
        holder.payload.allowed_paths
        == tuple(item.path for item in lease.paths)
        == (PLAN,)
    )
    assert read_enumerated_direct_ref(repo, BRANCH) == source.commit
    assert git(root, "rev-parse", "HEAD") == source.commit
    return fixture


@pytest.mark.parametrize("prepare", (False, True), ids=("plain", "local-preparation"))
def test_installed_local_pickup_and_explanation(tmp_path, prepare):
    declaration = b'operation = "core.attempt.begin-or-resume"'
    profile = PROFILE
    if prepare:
        profile = profile.replace(
            declaration, declaration + b'\nprepare = ["core.dev.prepare-binding"]'
        )
    fixture = setup_pickup(tmp_path, profile)
    repo = fixture.repo
    original = repo.tip()
    before = repo.read_blobs(original.tree, (JOURNAL,))[JOURNAL]
    branch = read_enumerated_direct_ref(repo, BRANCH)
    ref = read_enumerated_direct_ref(repo, "refs/heads/trunk")

    explained, status = fixture.explain()
    assert status == 0 and repo.tip() == original
    assert (explained["read"]["commit"], explained["read"]["tree"]) == (
        original.revision,
        original.tree,
    )
    details = explained["read"]["transition"]
    assert details["outcome"] == "completed", details
    assert details["next_command"] == [
        "aitm",
        "promote",
        str(STORY),
        "--target",
        "dev",
        *map(str, fixture.scope),
    ]
    guards = {guard["guard"]: guard for guard in details["guards"]}
    assert guards[PICKUP]["status"] == guards[BINDING]["status"] == "pass"
    if prepare:
        assert guards[PREPARE]["status"] == "pass"
        assert guards[PREPARE]["code"] == "qualified-local-binding-preparation"
    else:
        assert PREPARE not in guards

    promoted, status = fixture.promote()
    assert status == 0 and promoted["local"] == "completed", promoted
    assert promoted["publication"] == "not-applicable"
    assert read_enumerated_direct_ref(repo, BRANCH) == branch
    assert read_enumerated_direct_ref(repo, "refs/heads/trunk") == ref
    tip = repo.tip()
    raw = repo.read_blobs(tip.tree, (JOURNAL,))[JOURNAL]
    assert raw.startswith(before)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.state_id == "dev"
    attempt = current_attempt(state)
    assert attempt.initial_implementation_event is not None
    assert (
        attempt.started.attempt,
        attempt.generation,
        attempt.binding,
        attempt.source,
    ) == (
        fixture.lease.attempt,
        fixture.lease.generation,
        fixture.lease.identity,
        fixture.lease.source,
    )
    assert (
        attempt.started.plan_generation
        == state.domains["lifecycle"].jit.plan_generation
    )
    assert not attempt.started.provisional
    (clock,) = attempt.clocks
    (started,) = (
        validate_envelope(line)
        for line in raw.splitlines()
        if validate_envelope(line).type == "core.attempt.started"
    )
    assert clock.cause_event_id == started.id and clock.to_mode == "active"
    assert clock.used_millis == 0
    added = [validate_envelope(line) for line in raw[len(before) :].splitlines()]
    assert all(row.operation_id == promoted["operation_id"] for row in added)
    assert not any(row.type.startswith("core.transition.preparation.") for row in added)
    effective = {
        row.data["guard"]: row.data
        for row in added
        if row.type == "core.guard.evaluated"
    }
    assert effective[BINDING]["ok"]
    if prepare:
        assert effective[PREPARE]["ok"]
        assert effective[PREPARE]["code"] == guards[PREPARE]["code"]
        assert effective[PREPARE]["reason"] == guards[PREPARE]["reason"]

    # A fresh invocation cannot start or charge the current attempt a second time.
    repeated, repeated_status = fixture.promote()
    assert repeated_status != 0 and repeated["local"] != "completed"
    assert repo.read_blobs(repo.tip().tree, (JOURNAL,))[JOURNAL] == raw
