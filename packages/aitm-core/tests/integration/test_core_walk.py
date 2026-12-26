"""Installed ordinary C49 lifecycle, plus real shared publication recovery."""

from dataclasses import asdict, dataclass
from hashlib import sha256
from json import dumps, loads
from os import devnull, environ, pathsep
from pathlib import Path
from shutil import which
from subprocess import run
from sys import executable
from tomllib import loads as load_toml

import pytest

from aitm_core.cli.read import ExplainEvidence
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import (
    InitRequest,
    _active_installation,
    prepare_init,
    resume_init,
)
from aitm_core.setup.journal import state_directory
from aitm_core.signoff import CloseReceipt
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from aitm_core.store.publication import Publisher
from aitm_core.store.workspace import Workspace
from aitm_core.verification.local_candidate import qualify_local_candidate
from aitm_core.verification.receipts import VerificationReceipt
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c61 import (
    AUTHOR,
    CLOCK,
    PLANNING,
    PROFILE,
    STATES,
    TARGET,
    RecoveryWalk,
    _added,
    _coords,
    _person,
    _root,
    _rows,
    _write,
    cli,
)
from tests.integration.test_local_pickup import EXECUTABLE

DIRECTIVE = "core.directive.author-design"
CANDIDATE = "core.dev.review-candidate-current"
DESCRIBED = "core.story.description-complete"
HOUSEKEEPING = "record-delivery"
BEGIN = "core.attempt.begin-or-resume"
FINALIZE = "core.story.finalize-delivery"


@dataclass(frozen=True)
class FixturePolicy:
    name: str
    review: Path

    @property
    def profile(self):
        if self.name == "packaged":
            from aitm_core.setup.defaults import WORKFLOW

            return WORKFLOW
        declarations = []
        for name, entered, actions, exited in STATES:
            if self.name == "parkingless" and name == "ready-for-plan":
                continue
            if self.name == "directive-control" and name == "design":
                actions = (DIRECTIVE,)
            if self.name == "housekeeping" and name == "review":
                declarations.append((name, entered, actions, ()))
                declarations.append(
                    (HOUSEKEEPING, ("core.delivery.verified",), (), exited)
                )
            else:
                declarations.append((name, entered, actions, exited))
        text = PROFILE.replace('reopen_evidence = "review"\n', "")
        for name, entered, actions, exited in declarations:
            label = {
                "ready-for-plan": "Ready for Plan",
                HOUSEKEEPING: "Record delivered work",
            }.get(name, name.title())
            text += (
                f'\n[[states]]\nid = "{name}"\nlabel = "{label}"\n'
                f"onEnter = {dumps(entered)}\naction = {dumps(actions)}\nonExit = {dumps(exited)}\n"
            )
        closing = HOUSEKEEPING if self.name == "housekeeping" else "review"
        return (
            text
            + f'''
[[edges]]
from = "plan"
to = "dev"
prepare = ["core.dev.prepare-binding"]
operation = "{BEGIN}"

[[edges]]
from = "review"
to = "dev"
kind = "rework"
guards = ["core.review.rework-authorized"]
operation = "core.attempt.resume-for-rework"

[[edges]]
from = "{closing}"
to = "done"
operation = "{FINALIZE}"
'''
        )


@dataclass(frozen=True)
class QualificationReport:
    profile: str
    policy_digest: str
    planning_binding: Binding
    implementation_binding: Binding
    source: SourceSnapshot
    verification: VerificationReceipt
    explanations: tuple[ExplainEvidence, ...]
    route: tuple[tuple[str, str], ...]
    delivery: VerifiedDeliveryProof
    signoff: CloseReceipt
    restarted_operation: str
    terminal_planning: SourceSnapshot


def _isolated_git(monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.delenv("PYTHONPATH", raising=False)


def _install(fixture, scratch, *, shared):
    root = scratch / "work"
    bare = scratch / "planning.git" if shared else None
    init = (
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--planning-branch",
        "planning",
    )
    authored = (".aitm.toml", "aitm-workflow.toml", ".gitignore")
    if shared:
        seed = scratch / "seed"
        _root(seed)
        git(scratch, "init", "-q", "--bare", str(bare))
        git(seed, "remote", "add", "planning-fixture", str(bare))
        request = InitRequest(
            repository=seed,
            default_branch="trunk",
            planning_branch="planning",
            code_remote=None,
            planning_remote="planning-fixture",
            review_policy=fixture.review.read_text(),
            workflow=fixture.profile,
        )
        proposal = prepare_init(request)
        assert (
            resume_init(request, proposal.operation_id).command.publication == "pending"
        )
        git(seed, "add", *authored)
        git(seed, "commit", "-qm", "Commit the prepared local policy and shared route")
        resume_init(request, proposal.operation_id)
        assert git(bare, "rev-parse", PLANNING) == proposal.initial_tip
        git(scratch, "clone", "-q", "--no-local", str(seed), str(root))
        git(root, "remote", "remove", "origin")
        git(root, "remote", "add", "planning-fixture", str(bare))
        git(root, "fetch", "-q", "planning-fixture", f"{PLANNING}:{PLANNING}")
        git(root, "config", "user.name", "C49 fixture author")
        git(root, "config", "user.email", "author@example.invalid")
    else:
        _root(root)
        workflow = _write(scratch / "workflow.toml", fixture.profile)
        init += ("--review-policy", fixture.review)
        if fixture.name != "packaged":
            init += ("--workflow", workflow)
        proposal, exit_code = cli(root, *init)
        assert (proposal["local"], proposal["publication"], exit_code) == (
            "completed",
            "pending",
            4,
        ), proposal
        git(root, "add", *authored)
        git(root, "commit", "-qm", "Commit the prepared local policy")
    adopted, exit_code = cli(root, *init)
    assert (adopted["local"], exit_code) == ("completed", 0), adopted
    assert adopted["publication"] == ("verified" if shared else "not-applicable")
    config = root / ".aitm.toml"
    selected = config.read_text().replace('mode = "advisory"', 'mode = "enforce"')
    selected = selected.replace(
        'command = "uv run pytest"', 'command = "uv run python checker.py"'
    )
    _write(
        config,
        selected.replace('prepare_network = "deny"', 'prepare_network = "allow"'),
    )
    git(root, "add", ".aitm.toml")
    git(root, "commit", "-qm", "Select enforce mode and the locked checker")
    assert (root / "aitm-workflow.toml").read_text() == fixture.profile
    return root, bare


class LocalWalk(RecoveryWalk):
    """Reuse C61's installed author commands with C49's own exact policy and edges."""

    def __init__(self, fixture, scratch, *, shared=False):
        self.scratch = scratch
        self.fixture = fixture
        self.root, self.bare = _install(fixture, scratch, shared=shared)
        self.installation, _ = _active_installation(Repository(self.root, PLANNING))
        self.repo = self.installation.repository
        checked = preflight_policy(self.installation)
        self.policy = checked.policy
        assert self.policy.config.enforcement.mode == "enforce"
        assert self.installation.code_remote is None
        assert checked.views.shared.status == ("verified" if shared else "local-only")
        self.baseline = SourceSnapshot(
            commit=self.policy.revision, tree=self.policy.tree
        )
        self.read_flags = (
            "--anchor",
            _write(scratch / "anchor.json", self.installation.store.model_dump_json()),
            "--installation",
            state_directory(self.repo) / "installation.json",
        )
        body = _write(
            scratch / "scope.md",
            "# C49 ordinary workflow\n\nQualify exact local delivery.\n",
        )
        self.command("idea", "add", "Verify the local workflow", *self.read_flags)
        draft = self.command(
            "draft",
            "new",
            "Verify the local workflow",
            *self.read_flags,
            "--body-file",
            body,
        )
        issued = self.command(
            "graduate",
            "--draft",
            draft["entity"]["identity"],
            "--kind",
            "story",
            "--target",
            TARGET,
        )
        self.story = int(str(issued["issue"]).rsplit("-", 1)[-1])
        self.journal = story_event_path(self.story)
        self.directory = Path(self.journal).parent
        self.design, self.plan = (
            str(self.directory / role / "current.md") for role in ("design", "plan")
        )
        self.command(
            "describe",
            self.story,
            "--title",
            "Verify the local workflow",
            "--as",
            "maintainer",
            "--want",
            "ordinary local delivery",
            "--so-that",
            "the result is reproducible",
            "--scope-file",
            body,
            *self.read_flags,
        )
        self.explanations = []
        self.planning_binding = None

    def code_refs(self):
        refs = git(
            self.root, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads"
        )
        return tuple(row for row in refs.splitlines() if row.split()[0] != PLANNING)

    def invariant(self):
        snapshot, raw, _ = self.published()
        targets = (self.root / self.design, self.root / self.plan)
        authored = tuple(
            (
                self.blob(snapshot, path.relative_to(self.root)),
                path.read_bytes() if path.exists() else None,
            )
            for path in targets
        )
        return snapshot, raw, authored, self.code_refs()

    def explain(
        self,
        source,
        target,
        outcome="completed",
        *,
        operation=None,
        reason=None,
        directive=None,
    ):
        before = self.invariant()
        checked = preflight_policy(self.installation)
        refresh = ("--refresh",) if self.bare else ()
        result = self.command("explain", self.story, *self.read_flags, *refresh)["read"]
        snapshot, _, _, _ = before
        assert (result["commit"], result["tree"]) == (snapshot.revision, snapshot.tree)
        assert result["rows"][0]["state"] == source
        detail = ExplainEvidence.model_validate(result["transition"])
        assert (
            detail.source,
            detail.target,
            detail.operation,
            detail.outcome,
            detail.reason,
        ) == (
            source,
            target,
            operation,
            outcome,
            reason,
        ), detail
        pinned = checked.policy
        assert (
            detail.workflow,
            detail.workflow_revision,
            detail.policy_revision,
            detail.policy_digest,
            detail.mode,
        ) == (
            "delivery",
            pinned.workflow.digest,
            pinned.revision,
            pinned.source.digest,
            "enforce",
        )
        states = load_toml(self.fixture.profile)["states"]
        committed = self.repo.read_blobs(pinned.tree, ("aitm-workflow.toml",))[
            "aitm-workflow.toml"
        ]
        assert committed == self.fixture.profile.encode()
        placement = {
            state["id"]: tuple(
                action
                for action in state["action"]
                if action.startswith("core.directive.")
            )
            for state in states
        }
        assert placement[source] == ()
        assert placement[target] == ((directive,) if directive else ())
        assert self.invariant() == before
        self.explanations.append(detail)
        return detail

    def promote(self, destination, binding):
        if binding.purpose == "planning":
            self.planning_binding = binding
        states = load_toml(self.fixture.profile)["states"]
        if destination in {"design", "ready-for-plan"} and destination not in {
            state["id"] for state in states
        }:
            return
        if destination == "design":
            detail = self.explain("backlog", "design")
            _eligible_promote(detail, self.story, "design", binding)
            assert [
                (row.guard, row.slot, row.status, row.code) for row in detail.guards
            ] == [(DESCRIBED, "onExit", "pass", "description")]
        if destination == "dev":
            detail = self.explain("plan", "dev", operation=BEGIN)
            assert [
                (row.guard, row.slot, row.status, row.code) for row in detail.guards
            ] == [
                (
                    "core.plan.pickup-basis-current",
                    "onExit",
                    "pass",
                    "accepted-pickup-basis-current",
                ),
                (
                    "core.dev.prepare-binding",
                    "prepare",
                    "pass",
                    "qualified-local-binding-preparation",
                ),
                (
                    "core.dev.binding-ready",
                    "onEnter",
                    "pass",
                    "qualified-implementation-binding",
                ),
            ]
            _eligible_promote(detail, self.story, "dev", binding)
        super().promote(destination, binding)


def _eligible_promote(detail, story, target, binding):
    assert detail.next_command == tuple(
        map(str, ("aitm", "promote", story, "--target", target, *_coords(binding)))
    )
    assert detail.required_inputs == ()


def _unavailable_directive(fixture, scratch):
    scratch.mkdir()
    control = LocalWalk(FixturePolicy("directive-control", fixture.review), scratch)
    result = control.command("bind", control.story, "--session", AUTHOR)
    binding = Binding.model_validate_json(result["evidence"][0])
    detail = control.explain(
        "backlog",
        "design",
        "unavailable",
        reason=f"action unavailable: {DIRECTIVE}",
        directive=DIRECTIVE,
    )
    assert [(row.guard, row.slot, row.status, row.code) for row in detail.guards] == [
        (DESCRIBED, "onExit", "pass", "description")
    ]
    assert detail.pending_actions == ()
    assert not any(
        row["type"] == "core.state.changed" for row in _rows(control.published()[1])
    )
    assert binding.purpose == "planning"
    return detail


def _verified_review(walk, author, source):
    path, receipt = walk.managed(author)
    assert receipt.source == source and receipt.proven_assurance == "captured-export"
    snapshot, raw, _ = walk.published()
    binding = Workspace(walk.installation).require(
        author.scope, author.identity, author.generation, author.session
    )
    basis = qualify_local_candidate(
        walk.installation,
        binding=binding,
        checked=preflight_policy(walk.installation),
        snapshot=snapshot,
        raw=raw,
    )
    assert (basis.source.head, basis.source.tree, basis.source.input_manifest) == (
        source.commit,
        source.tree,
        receipt.capture_manifest,
    )
    assert basis.admission.execution_proof == receipt.proof
    intake = walk.review("c49-peer", author, basis.source, [_person(AUTHOR, "fixture")])
    (reviewed,) = _added(raw, walk.published()[1])
    assert reviewed["type"] == "core.review.recorded"
    assert reviewed["data"]["review_id"] == "c49-peer"
    assert reviewed["data"]["source"] == source.model_dump()
    assert "Retained source review c49-peer." in intake["evidence"]

    if walk.fixture.name == "default":
        output = path.with_name("stdout.log")
        exact = output.read_bytes()
        output.write_bytes(exact + b"unqualified output\n")
        try:
            held = walk.explain("dev", "review", "refused", reason="guard-refused")
            assert any(
                (item.guard, item.status, item.code)
                == (CANDIDATE, "unknown", "candidate-capture-unavailable")
                for item in held.guards
            ), held
            assert not any(
                row.status == "pass" and row.guard == CANDIDATE for row in held.guards
            )
        finally:
            output.write_bytes(exact)

    states = load_toml(walk.fixture.profile)["states"]
    target = next(i for i, state in enumerate(states) if CANDIDATE in state["onEnter"])
    current = walk.published()[2].domains["lifecycle"].workflow_state.state_id
    start = next(i for i, state in enumerate(states) if state["id"] == current)
    for step in states[start + 1 : target]:
        walk.promote(step["id"], author)
    source_state, review = states[target - 1 : target + 1]
    slots = {
        slot
        for slot, state in (("onExit", source_state), ("onEnter", review))
        if CANDIDATE in state[slot]
    }
    detail = walk.explain(source_state["id"], review["id"])
    _eligible_promote(detail, walk.story, review["id"], author)
    assert {(row.guard, row.slot, row.status, row.code) for row in detail.guards} == {
        (CANDIDATE, slot, "pass", "exact-local-candidate-verification-current")
        for slot in slots
    }
    before = walk.published()[1]
    walk.promote(review["id"], author)
    entry = walk.published()[1]
    guards = [
        row["data"]
        for row in _added(before, entry)
        if row["type"] == "core.guard.evaluated" and row["data"]["guard"] == CANDIDATE
    ]
    assert {(row["slot"], row["ok"]) for row in guards} == {
        (slot, True) for slot in slots
    }
    assert [
        row["local_candidate_admission"]
        for row in guards
        if "local_candidate_admission" in row
    ] == [basis.admission.model_dump(mode="json")]
    assert not any(row["type"] == CLOCK for row in _added(before, entry))
    reconcile = ("evidence", "reconcile", walk.story, *_coords(author))
    for first in (True, False):
        held, _ = cli(walk.root, *reconcile)
        assert (
            held["local"] == "unavailable"
            and "verified-delivery-required" in held["evidence"]
        )
        if first:
            reconciled = walk.published()[:2]
        else:
            assert walk.published()[:2] == reconciled
    activated, stop = _added(entry, reconciled[1])
    assert (activated["type"], stop["type"]) == ("core.review.activated", CLOCK)
    assert (
        activated["data"]["review_id"] == "c49-peer"
        and activated["ts"] > reviewed["ts"]
    )
    assert activated["data"]["local_candidate_admission"] == basis.admission.model_dump(
        mode="json"
    )
    assert (
        stop["data"]["cause_event_id"] == activated["id"]
        and stop["data"]["to"] == "review-stopped"
    )
    assert stop["operation_id"] == activated["operation_id"] != reviewed["operation_id"]
    return receipt, activated


def _integrate_and_close(walk, author, source, activation):
    args = (
        "deliver",
        "--story",
        walk.story,
        "--review",
        "c49-peer",
        "--merge-base",
        walk.baseline.commit,
        "--method",
        "merge",
        *_coords(author),
    )
    premerge = walk.invariant()
    held, status = cli(walk.root, *args)
    assert status != 0 and held["local"] in {"refused", "unavailable"}
    assert walk.invariant() == premerge

    target = walk.scratch / "target-worktree"
    git(walk.root, "worktree", "add", str(target), "trunk")
    git(
        target,
        "-c",
        "user.name=C49 distinct integrator",
        "-c",
        "user.email=integrator@example.invalid",
        "merge",
        "--no-ff",
        "-m",
        f"Integrate reviewed story #{walk.story}",
        source.commit,
    )
    merged = git(target, "rev-parse", "HEAD")
    parents = (walk.baseline.commit, source.commit)
    assert tuple(git(target, "show", "-s", "--format=%P", merged).split()) == parents
    assert (
        git(target, "show", "-s", "--format=%cn <%ce>")
        == "C49 distinct integrator <integrator@example.invalid>"
    )

    integrated_refs = walk.code_refs()
    observed = walk.command(*args, publication=walk.publication)
    snapshot, raw, state = walk.published()
    (row,) = state.domains["evidence"].facts["core.delivery.verified"]
    path = delivery_proof_path(walk.story, row.payload.receipt_digest)
    proof = read_delivery_proof(walk.blob(snapshot, path), row.payload)
    assert isinstance(proof, VerifiedDeliveryProof)
    assert (
        proof.authority,
        proof.method,
        proof.target.ref,
        proof.result.commit,
        proof.ordered_parents,
    ) == (
        "ordinary-git",
        "merge",
        TARGET,
        merged,
        parents,
    )
    assert proof.review.activation_event == activation["id"]
    assert row.envelope.operation_id == observed["operation_id"]
    assert [item["type"] for item in _added(premerge[1], raw)] == [
        "core.delivery.verified"
    ]
    assert walk.code_refs() == integrated_refs

    closing = "review"
    if walk.fixture.name == "housekeeping":
        phase = walk.explain("review", HOUSEKEEPING)
        _eligible_promote(phase, walk.story, HOUSEKEEPING, author)
        assert [
            (row.guard, row.slot, row.status, row.code) for row in phase.guards
        ] == [("core.delivery.verified", "onEnter", "pass", "local-delivery-current")]
        walk.promote(HOUSEKEEPING, author)
        entered = _added(raw, walk.published()[1])
        assert [row["type"] for row in entered] == [
            "core.guard.evaluated",
            "core.state.changed",
        ]
        assert (
            entered[0]["data"]["local_delivery_phase"]["delivery_event"]
            == row.envelope.id
        )
        closing = HOUSEKEEPING
    preclose = walk.published()[1]
    command = walk.signoff("completion", author)
    if walk.fixture.name == "packaged":
        _write(
            walk.root / walk.directory / "retro" / "completion.md",
            "# Delivery\nDate: 2026-12-17\nCycle: 1\nOutcome: delivered\nEvidence: verified local delivery\nGaps: unpriced offline session\nLessons: retain receipts\nUsage: unknown (exclude from training)\n",
        )
    signed = walk.once(command)
    terminal, final_raw, done = walk.published()
    closure = _added(preclose, final_raw)
    for kind in (
        "core.signoff.recorded",
        "core.outcome.recorded",
        "core.state.changed",
        "core.attempt.closed",
        CLOCK,
        "core.session.ended",
    ):
        (fact,) = [row for row in closure if row["type"] == kind]
        assert fact["operation_id"] == signed["operation_id"]
    (change,) = [row for row in closure if row["type"] == "core.state.changed"]
    assert (
        change["data"]["edge"]["source"],
        change["data"]["edge"]["target"],
        change["data"]["edge"]["id"],
    ) == (
        closing,
        "done",
        FINALIZE,
    )
    assert done.domains["lifecycle"].workflow_state.state_id == "done"
    assert (
        done.domains["lifecycle"].signoff.verdict == "delivered"
        and current_attempt(done).closed
    )
    close = CloseReceipt.model_validate_json(
        walk.blob(terminal, walk.close_path(signed["operation_id"]))
    )
    assert (
        close.disposition == "delivered"
        and close.delivery_digest == row.payload.receipt_digest
    )
    if walk.fixture.name == "packaged":
        from aitm_core.housekeeping.routes import retained
        from aitm_core.machine.housekeeping import CHECKS

        manifest = retained(walk.repo, terminal, close)

        assert signed["publication"] == "verified"
        assert git(walk.bare, "rev-parse", PLANNING) == terminal.revision
        assert len(CHECKS) == 14
        assert manifest["slots"] == [["onEnter", key] for key in CHECKS]
        assert [r["decision"]["code"] for r in manifest["results"]] == list(CHECKS)
        assert all(r["decision"]["status"] == "pass" for r in manifest["results"])
        assert retained(walk.repo, walk.published()[0], close) == manifest
    assert close.author.session == author.session
    assert f"delivery:{row.envelope.id}" in close.proof_refs
    assert sha256(walk.blob(terminal, close.retro)).hexdigest() == close.retro_digest
    assert walk.code_refs() == integrated_refs
    return proof, close, signed["operation_id"], terminal, final_raw


def run_core_walk(
    fixture_policy: FixturePolicy, local_repository: Path
) -> QualificationReport:
    """Qualify the exact profile with installed actions in a disposable repository."""
    walk = LocalWalk(
        fixture_policy, local_repository, shared=fixture_policy.name == "packaged"
    )
    assert (walk.bare is not None) == (fixture_policy.name == "packaged")
    if fixture_policy.name == "default":
        walk.explanations.append(
            _unavailable_directive(
                fixture_policy, local_repository / "directive-control"
            )
        )
    author = walk.pickup()
    active = current_attempt(walk.published()[2])
    assert active.clock_mode == "active" and active.generation == author.generation
    assert active.source == walk.baseline and active.binding == author.identity
    assert len(active.clocks) == 1
    source = walk.work(author)
    receipt, activation = _verified_review(walk, author, source)
    proof, close, replay, terminal, raw = _integrate_and_close(
        walk, author, source, activation
    )
    route = tuple(
        (row["data"]["from"]["state_id"], row["data"]["to"]["state_id"])
        for row in _rows(raw)
        if row["type"] == "core.state.changed"
    )
    return QualificationReport(
        fixture_policy.name,
        walk.policy.source.digest,
        walk.planning_binding,
        author,
        source,
        receipt,
        tuple(walk.explanations),
        route,
        proof,
        close,
        replay,
        SourceSnapshot(commit=terminal.revision, tree=terminal.tree),
    )


@pytest.mark.parametrize(
    "profile", ["default", "parkingless", "housekeeping", "packaged"]
)
def test_complete_cli_walk(tmp_path, policy_inputs, profile, monkeypatch):
    _isolated_git(monkeypatch)
    report = run_core_walk(FixturePolicy(profile, Path(policy_inputs[1])), tmp_path)
    assert report.profile == profile
    workflow = load_toml(FixturePolicy(profile, Path(policy_inputs[1])).profile)
    route = [state["id"] for state in workflow["states"]]
    route = route[: route.index(workflow["lifecycle"]["terminal"]) + 1]
    assert report.route == tuple(zip(route, route[1:]))
    assert (
        report.planning_binding.generation + 1
        == report.implementation_binding.generation
    )
    assert report.planning_binding.identity == report.implementation_binding.identity
    assert (report.planning_binding.purpose, report.implementation_binding.purpose) == (
        "planning",
        "implementation",
    )
    assert (
        report.verification.source == report.source == report.delivery.mapping[0].source
    )
    assert report.signoff.operation == report.restarted_operation
    _write(
        tmp_path / "qualification.json",
        dumps(
            asdict(report),
            default=lambda model: model.model_dump(mode="json"),
            indent=2,
        ),
    )


GIT_FAULT = """
import json
import os
from pathlib import Path
import subprocess
import sys

real = os.environ["C49_REAL_GIT"]
local = Path(os.environ["C49_LOCAL"])
bare = os.environ["C49_BARE"]
trace = Path(os.environ["C49_TRACE"])
marker = Path(os.environ["C49_MARKER"])
ref = "refs/heads/planning"
argv = sys.argv[1:]
args = argv[2:]
belongs = argv[:1] == ["-C"] and len(argv) > 2 and Path(argv[1]).resolve() == local
armed = os.environ.get("C49_DROP_ACK") == "1"


def record(kind, **facts):
    with trace.open("a") as stream:
        stream.write(json.dumps({"kind": kind, **facts}) + "\\n")


def tip():
    return subprocess.check_output((real, "-C", bare, "rev-parse", ref), text=True).strip()


if belongs and armed and args[:2] == ["push", "--porcelain"] and args[-2] == bare and args[-1].endswith(":" + ref):
    assert not marker.exists(), "The selected publication must push only once."
    before = tip()
    completed = subprocess.run((real, *argv), capture_output=True, text=True)
    after = tip()
    record("receive-pack", before=before, after=after, status=completed.returncode)
    assert completed.returncode == 0 and after != before and after == args[-1].split(":")[0], completed
    marker.write_text(after)
    sys.stderr.write("fixture transport dropped the acknowledged planning publication\\n")
    raise SystemExit(69)

if belongs and args == ["ls-remote", "--refs", "--exit-code", "--", bare, ref]:
    if armed and marker.exists():
        record("masked-advertisement")
        sys.stderr.write("fixture transport hid the selected planning advertisement\\n")
        raise SystemExit(69)
    completed = subprocess.run((real, *argv), capture_output=True)
    record("advertisement", status=completed.returncode, result=completed.stdout.decode())
    sys.stdout.buffer.write(completed.stdout)
    sys.stderr.buffer.write(completed.stderr)
    raise SystemExit(completed.returncode)

os.execv(real, [real, *argv])
"""


def test_default_publication_pending(tmp_path, policy_inputs, monkeypatch):
    _isolated_git(monkeypatch)
    walk = LocalWalk(
        FixturePolicy("default", Path(policy_inputs[1])), tmp_path, shared=True
    )
    result = walk.command("bind", walk.story, "--session", AUTHOR)
    binding = Binding.model_validate_json(result["evidence"][0])
    read_args = ("show", walk.story, *walk.read_flags, "--refresh")
    initial = walk.command(*read_args)["read"]
    assert (
        initial["rows"][0]["state"] == "backlog"
        and initial["shared_freshness"] == "verified"
    )
    before, raw, _ = walk.published()
    assert initial["commit"] == before.revision
    code_refs = walk.code_refs()

    real_git = which("git")
    assert real_git
    shim = _write(tmp_path / "bin" / "git", f"#!{executable}\n" + GIT_FAULT.lstrip())
    shim.chmod(0o755)
    trace = tmp_path / "transport.jsonl"
    marker = tmp_path / "acknowledged-tip"
    env = dict(
        environ,
        PATH=str(shim.parent) + pathsep + environ["PATH"],
        C49_REAL_GIT=real_git,
        C49_LOCAL=str(walk.root.resolve()),
        C49_BARE=str(walk.bare.resolve()),
        C49_TRACE=str(trace),
        C49_MARKER=str(marker),
    )

    def installed(label, args, *, armed=False):
        invocation = (EXECUTABLE, "--json", *map(str, args))
        process = run(
            invocation,
            cwd=walk.root,
            env=dict(env, C49_DROP_ACK="1" if armed else "0"),
            capture_output=True,
            text=True,
            check=False,
        )
        assert process.stdout, (invocation, process.returncode, process.stderr)
        response = loads(process.stdout)
        _write(tmp_path / f"{label}.json", dumps(response))
        return response, process.returncode

    transition = ("promote", walk.story, "--target", "design", *_coords(binding))
    result, status = installed("pending", transition, armed=True)
    assert (result["local"], result["publication"], status) == (
        "completed",
        "pending",
        4,
    ), result
    original = result["operation_id"]
    assert original and any(
        "a fresh validated shared planning tip is unavailable" in item
        for item in result["evidence"]
    )
    written, journal, state = walk.published()
    assert written.revision == marker.read_text() != before.revision
    assert (
        git(walk.bare, "rev-list", "--count", f"{before.revision}..{written.revision}")
        == "1"
    )

    transport = _rows(trace.read_bytes())
    (push,) = [item for item in transport if item["kind"] == "receive-pack"]
    assert push == {
        "kind": "receive-pack",
        "before": before.revision,
        "after": written.revision,
        "status": 0,
    }
    masked = [
        i for i, item in enumerate(transport) if item["kind"] == "masked-advertisement"
    ]
    assert masked and min(masked) > transport.index(push)
    assert all(written.revision not in item.get("result", "") for item in transport)

    restored, status = installed("restored", read_args)
    assert (restored["local"], status) == ("completed", 0), restored
    observation = restored["read"]
    assert observation["commit"] == observation["shared_commit"] == written.revision
    assert observation["tree"] == written.tree
    assert (
        observation["shared_freshness"] == "verified"
        and observation["matches_shared_tip"] is True
    )
    assert observation["rows"][0]["state"] == "design"
    assert restored["operation_id"] != original
    repeated, status = installed("repeated", read_args)
    assert (repeated["local"], status) == ("completed", 0)
    assert repeated["read"] == observation
    assert walk.published()[:2] == (written, journal) and walk.code_refs() == code_refs
    tail = _rows(trace.read_bytes())[len(transport) :]
    assert all(item["kind"] != "receive-pack" for item in tail)
    assert any(
        item["kind"] == "advertisement" and written.revision in item["result"]
        for item in tail
    )
    (changed,) = [
        row for row in _added(raw, journal) if row["type"] == "core.state.changed"
    ]
    assert changed["operation_id"] == original
    assert (changed["data"]["from"]["state_id"], changed["data"]["to"]["state_id"]) == (
        "backlog",
        "design",
    )
    assert state.domains["lifecycle"].workflow_state.state_id == "design"
    record_path = _record_path(original)
    record = walk.blob(written, record_path)
    remote_record = git(walk.bare, "show", f"{written.revision}:{record_path}")
    assert record.decode().rstrip() == remote_record
    retained = loads(record)["command"]
    assert (retained["operation_id"], retained["local"]) == (original, "completed")
    request_ref = Publisher(walk.installation)._request_ref(original)
    assert (
        loads(git(walk.root, "cat-file", "blob", request_ref))["operation_id"]
        == original
    )


def test_local_code_bootstraps_with_verified_shared_planning(
    tmp_path, policy_inputs, monkeypatch
):
    _isolated_git(monkeypatch)
    root = tmp_path / "code"
    bare = tmp_path / "planning.git"
    _root(root)
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(root, "remote", "add", "pilot-planning", str(bare))
    arguments = (
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--planning-remote",
        "pilot-planning",
        *policy_inputs,
    )
    proposed, code = cli(root, *arguments)
    assert (proposed["publication"], code) == ("pending", 4)
    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Install local code policy with shared planning")
    for _ in range(2):
        installed, code = cli(root, *arguments)
        assert (installed["publication"], code) == ("verified", 0), installed
    installation, _ = _active_installation(Repository(root, PLANNING))
    selected = preflight_policy(installation)
    assert installation.code_remote is None
    assert selected.views.shared.status == "verified"
    assert selected.views.shared.valid_tip == git(bare, "rev-parse", PLANNING)
