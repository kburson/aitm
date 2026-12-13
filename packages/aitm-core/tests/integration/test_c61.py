"""Installed ordinary evidence recovery over local and real shared planning."""

from dataclasses import asdict, replace
from hashlib import sha256
from json import dumps, loads
from os import devnull
from pathlib import Path
from subprocess import run

import pytest

from aitm_core.cli.lifecycle import handle
from aitm_core.delivery.intent import DeliveryIntent
from aitm_core.delivery.recovery import (
    RecoveryCloseoutHistory,
    _delivery_review,
    read_recovery_closeouts,
)
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import ImplementationBinding
from aitm_core.machine.preparation import PreparationReceipt
from aitm_core.models.attempts import RecoveryAuthority, SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.recovery_terminal import TerminalCheckpoint, read_terminal_checkpoint
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.reviews.recovery import RecoveryReviewBasis, read_recovery_review_basis
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.setup.init import (
    InitRequest,
    _active_installation,
    prepare_init,
    resume_init,
)
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.verification.local_candidate import qualify_local_candidate
from aitm_core.verification.receipts import VerificationReceipt
from aitm_core.verification.recovery import (
    CurrentRecoveryVerificationEffect,
    RecoveryVerificationSubject,
    qualify_current_recovery_effectiveness,
)
from tests.integration.test_c08 import git, identify
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_local_pickup import EXECUTABLE
from tests.support.c26 import _review

TARGET = "refs/heads/trunk"
PLANNING = "refs/heads/planning"
ATTEMPT = "c61-attempt"
AUTHOR = "fixture"
SESSION = "c61-evidence-holder"
REASON = "Recover the exact reviewed terminal work"
CLOCK = "core.attempt.clock.changed"
MARKER = b"c61 exact committed work"
PROFILE = """
schema = "aitm.workflow/v1"
id = "delivery"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "done"
non_delivery = "done"
reopen_design = "design"
reopen_plan = "plan"
reopen_evidence = "review"

[recovery]
design_rework = "design"
implementation_rework = "dev"
trip = "plan"
scope_pivot = "plan"
"""
STATES = (
    (
        "backlog",
        ("core.story.identity-recorded",),
        (),
        ("core.story.description-complete",),
    ),
    ("design", (), (), ("core.design.accepted-current",)),
    ("refine", ("core.design.accepted-current",), (), ("core.refine.complete",)),
    ("ready-for-plan", ("core.refine.complete",), (), ("core.plan.admission-ready",)),
    ("plan", ("core.plan.admission-ready",), (), ("core.plan.pickup-basis-current",)),
    ("dev", ("core.dev.binding-ready",), (), ("core.dev.review-candidate-current",)),
    ("review", ("core.dev.review-candidate-current",), (), ("core.closeout.complete",)),
    (
        "done",
        ("core.closeout.terminal-disposition-valid",),
        ("core.backlog.project",),
        (),
    ),
)
EDGES = """
[[edges]]
from = "plan"
to = "dev"
prepare = ["core.dev.prepare-binding"]
operation = "core.attempt.begin-or-resume"

[[edges]]
from = "review"
to = "dev"
kind = "rework"
guards = ["core.review.rework-authorized"]
operation = "core.attempt.resume-for-rework"

[[edges]]
from = "review"
to = "done"
operation = "core.story.finalize-delivery"

[[edges]]
from = "done"
to = "review"
kind = "reopen"
operation = "core.story.reopen"
guards = ["core.recovery.terminal-checkpoint-current"]
"""


def cli(root, *args):
    argv = (EXECUTABLE, "--json", *map(str, args))
    process = run(argv, cwd=root, capture_output=True, text=True, check=False)
    assert process.stdout, (argv, process.returncode, process.stderr)
    return loads(process.stdout), process.returncode


def _write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content if isinstance(content, bytes) else content.encode())
    return path


def _json(path, data):
    return _write(path, dumps(data))


def _profile():
    return (
        PROFILE
        + "".join(
            f'\n[[states]]\nid = "{name}"\nlabel = "{name.title()}"\n'
            f"onEnter = {dumps(enter)}\naction = {dumps(action)}\nonExit = {dumps(exit_)}\n"
            for name, enter, action, exit_ in STATES
        )
        + EDGES
    )


def _root(path):
    path.mkdir()
    git(path, "init", "-q", "-b", "trunk")
    identify(path)
    git(path, "commit", "--allow-empty", "-qm", "Start isolated ordinary work")


def _bootstrap(scratch, shared, policy_inputs):
    root = scratch / "work"
    bare = scratch / "planning.git" if shared else None
    profile = _profile()
    review = Path(policy_inputs[1])
    workflow = _write(scratch / "workflow.toml", profile)
    init = (
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--planning-branch",
        "planning",
    )
    bootstrap = (".aitm.toml", "aitm-workflow.toml", ".gitignore")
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
            review_policy=review.read_text(),
            workflow=profile,
        )
        proposal = prepare_init(request)
        assert (
            resume_init(request, proposal.operation_id).command.publication == "pending"
        )
        git(seed, "add", *bootstrap)
        git(seed, "commit", "-qm", "Commit exact shared planning route")
        resume_init(request, proposal.operation_id)
        assert git(bare, "rev-parse", PLANNING) == proposal.initial_tip
        git(scratch, "clone", "-q", "--no-local", str(seed), str(root))
        identify(root)
        git(root, "remote", "remove", "origin")
        git(root, "remote", "add", "planning-fixture", str(bare))
        git(root, "fetch", "-q", "planning-fixture", f"{PLANNING}:{PLANNING}")
    else:
        _root(root)
        init += ("--review-policy", review, "--workflow", workflow)
        before, _ = cli(root, *init)
        assert before["publication"] == "pending", before
        git(root, "add", *bootstrap)
        git(root, "commit", "-qm", "Commit exact local planning route")
    adopted, exit_code = cli(root, *init)
    assert (exit_code, adopted["local"]) == (0, "completed"), adopted
    config = root / ".aitm.toml"
    original = config.read_text()
    _write(
        config,
        original.replace(
            'command = "uv run pytest"', 'command = "uv run python checker.py"'
        ).replace('prepare_network = "deny"', 'prepare_network = "allow"'),
    )
    git(root, "add", ".aitm.toml")
    git(root, "commit", "-qm", "Select the dependency-free managed checker")
    return root, bare


def _coords(binding):
    return (
        "--binding",
        binding.identity,
        "--generation",
        binding.generation,
        "--session",
        binding.session,
    )


def _rows(raw):
    return [loads(row) for row in raw.splitlines()]


def _added(before, after):
    assert after.startswith(before)
    return _rows(after[len(before) :])


def _clocks(raw):
    return tuple(
        line for line in raw.splitlines(keepends=True) if loads(line)["type"] == CLOCK
    )


def _person(session, provider="independent", namespace="fixture"):
    return {"namespace": namespace, "session": session, "provider": provider}


def _identity_map(path, *people):
    return _json(
        path,
        {
            "evidence": "Distinct, attributable C61 fixture sessions",
            "bindings": [
                {
                    "participant": person,
                    "session_id": person["session"],
                    "provider_family": person["provider"],
                }
                for person in people
            ],
        },
    )


class RecoveryWalk:
    def __init__(self, scratch, shared, policy_inputs):
        self.scratch = scratch
        self.root, self.bare = _bootstrap(scratch, shared, policy_inputs)
        self.installation, _ = _active_installation(Repository(self.root, PLANNING))
        self.repo = self.installation.repository
        checked = preflight_policy(self.installation)
        assert self.installation.code_remote is None
        assert checked.policy.config.enforcement.mode == "advisory"
        assert checked.views.shared.status == ("verified" if shared else "local-only")
        self.baseline = SourceSnapshot(
            commit=checked.policy.revision, tree=checked.policy.tree
        )
        self.read_flags = (
            "--anchor",
            _write(scratch / "anchor.json", self.installation.store.model_dump_json()),
            "--installation",
            state_directory(self.repo) / "installation.json",
        )
        body = _write(
            scratch / "scope.md",
            "# C61 scope\n\nRecover only the exact originally reviewed work.\n",
        )
        self.command("idea", "add", "Evidence-only recovery", *self.read_flags)
        draft = self.command(
            "draft",
            "new",
            "Evidence-only recovery",
            *self.read_flags,
            "--body-file",
            body,
        )
        self.draft = draft["entity"]["identity"]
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
            "Evidence-only recovery",
            "--as",
            "maintainer",
            "--want",
            "original proof restored",
            "--so-that",
            "delivery is attributable",
            "--scope-file",
            body,
            *self.read_flags,
        )

    def command(self, *args, outcome="completed", publication=None):
        result, exit_code = cli(self.root, *args)
        assert result["local"] == outcome, (args, result, exit_code)
        if outcome == "completed":
            assert exit_code == 0, (args, result)
            if publication is not None:
                assert result["publication"] == publication, (args, result)
        return result

    @property
    def publication(self):
        return "verified" if self.bare else "not-applicable"

    def blob(self, snapshot, path):
        return self.repo.read_blobs(snapshot.tree, (str(path),))[str(path)]

    def state(self):
        snapshot = self.repo.tip()
        raw = self.blob(snapshot, self.journal)
        return snapshot, raw, fold(raw.splitlines(keepends=True), core_reducers())

    def published(self):
        snapshot, raw, state = self.state()
        if self.bare:
            assert git(self.bare, "rev-parse", PLANNING) == snapshot.revision
        return snapshot, raw, state

    def refs(self, work_ref):
        return tuple(git(self.root, "rev-parse", ref) for ref in (work_ref, TARGET))

    def promote(self, destination, binding):
        self.command(
            "promote",
            self.story,
            "--target",
            destination,
            *_coords(binding),
            publication=self.publication,
        )

    def document(self, role, path, level, binding, identities):
        header = {
            "schema": "aitm.doc/v1",
            "story": self.story,
            "role": role,
            "title": f"C61 {role}",
        }
        if role == "plan":
            header["source"] = f"source:{self.baseline.commit}:{self.baseline.tree}"
        initial = (
            b"---\n" + dumps(header).encode() + b"\n---\nExact evidence recovery.\n"
        )
        final = initial + b"Hold on any different source or authority.\n"
        _write(self.root / path, initial)
        self.command("sync", self.story, *_coords(binding), "--path", path)
        self.command(
            "review",
            "open",
            "--story",
            self.story,
            "--doc",
            path,
            "--level",
            level,
            *self.read_flags,
        )
        (review_id,) = [
            key
            for key, review in self.state()[2]
            .domains["evidence"]
            .document_reviews.items()
            if review.path == path
        ]
        bundle = self.scratch / f"{role}-bundle"
        _review(bundle, path, level, initial, final)
        for item in bundle.glob("*.md"):
            content = item.read_text().replace("story: 16\n", f"story: {self.story}\n")
            if level == "sar" and item.name.startswith("reviewer-response-"):
                content = content.replace(
                    "reviewer_session: fixture\n", "reviewer_session: plan-reviewer\n"
                )
            item.write_text(content)
        self.command(
            "review",
            "import",
            bundle,
            "--story",
            self.story,
            "--doc",
            path,
            *_coords(binding),
            "--identity-map",
            identities,
            "--expected-base",
            sha256(initial).hexdigest(),
            "--record",
            review_id,
        )
        self.command(
            role,
            "accept",
            "--story",
            self.story,
            "--doc",
            path,
            *_coords(binding),
            "--identity-map",
            identities,
            "--review",
            review_id,
        )
        assert (self.root / path).read_bytes() == final
        assert (
            self.state()[2].domains["lifecycle"].accepted_documents[role].raw_digest
            == sha256(final).hexdigest()
        )

    def pickup(self):
        identities = _identity_map(
            self.scratch / "document-identities.json",
            _person(AUTHOR, "fixture", "recorded-session"),
            _person("plan-reviewer", "fixture", "recorded-session"),
            _person("other", "other", "recorded-session"),
        )
        acquired = self.command(
            "bind",
            self.story,
            "--session",
            AUTHOR,
            "--path",
            self.design,
            "--path",
            self.plan,
        )
        planning = Binding.model_validate_json(acquired["evidence"][0])
        self.promote("design", planning)
        self.document("design", self.design, "xpr", planning, identities)
        self.promote("refine", planning)
        self.estimate("refine", planning)
        self.promote("ready-for-plan", planning)
        self.promote("plan", planning)
        self.document("plan", self.plan, "sar", planning, identities)
        self.estimate("plan", planning)
        result = self.command(
            "bind",
            self.story,
            "--implementation",
            "--recover",
            planning.identity,
            "--generation",
            planning.generation,
            "--attempt",
            ATTEMPT,
            "--branch",
            "refs/heads/c61-author",
            "--branch-mode",
            "create",
            "--commit",
            self.baseline.commit,
            "--tree",
            self.baseline.tree,
            "--session",
            AUTHOR,
            "--session-namespace",
            "fixture",
            "--session-provider",
            "fixture",
            "--path",
            self.design,
            "--path",
            self.plan,
        )
        author = Binding.model_validate_json(result["evidence"][0])
        self.command(
            "jit",
            "--story",
            self.story,
            *_coords(author),
            "--attempt",
            ATTEMPT,
            "--attempt-generation",
            author.generation,
            "--baseline",
            self.baseline.commit,
            "--coverage",
            self.plan,
        )
        if self.bare:
            self.shared_pickup(author)
        else:
            self.promote("dev", author)
        self.published()
        return author

    def estimate(self, phase, binding):
        self.command(
            "estimate",
            "--story",
            self.story,
            *_coords(binding),
            "--phase",
            phase,
            "--hours",
            "1",
            "--basis",
            "clock",
            "--size",
            "S",
            "--priority",
            "P1",
            "--source",
            "review",
            "--rationale",
            "One isolated evidence recovery walk",
        )

    def shared_pickup(self, author):
        # The one fixture adapter supplies only the observed pre-Develop intent and C16 holder.
        def live_binding():
            binding = Workspace(self.installation).require(
                author.scope, author.identity, author.generation, author.session
            )
            assert (binding.source, binding.branch) == (author.source, author.branch)
            assert self.repo.require_direct_ref(author.branch) == author.source.commit
            assert self.repo.read_tree(author.source.commit).tree == author.source.tree
            return binding

        def prepared(intent):
            checked = preflight_policy(self.installation)
            snapshot = self.repo.tip()
            assert checked.views.shared.status == "verified"
            assert checked.views.shared.valid_tip == snapshot.revision
            assert self.blob(snapshot, intent.path) == intent.content
            binding = live_binding()
            assert (
                intent.scope.store,
                intent.scope.owner.binding,
                intent.scope.owner.generation,
                intent.scope.attempt,
            ) == (
                snapshot.store,
                binding.identity,
                binding.generation,
                binding.attempt,
            )
            return PreparationReceipt(intent.digest, ("exact-published-c16-intent",))

        def qualifies(call, submitted):
            binding = live_binding()
            assert submitted.identity == binding.identity
            assert call.story.story_id == self.story
            assert (
                call.story.delivery_target.repository
                == self.installation.code_repository
            )
            assert call.story.delivery_target.ref == TARGET
            return ImplementationBinding(
                call.snapshot,
                self.story,
                binding.identity,
                binding.generation,
                binding.branch,
                binding.source,
                call.story.delivery_target,
                binding.attempt,
            )

        # lifecycle.handle takes the installed cwd, as does its normal CLI dispatcher.
        with pytest.MonkeyPatch.context() as patch:
            patch.chdir(self.root)
            result = handle(
                ("promote",),
                tuple(map(str, (self.story, "--target", "dev", *_coords(author)))),
                ports=ServicePorts(
                    transition_preparation=prepared, implementation_binding=qualifies
                ),
            )
        assert (result.local, result.publication) == ("completed", "verified"), result

    def work(self, author):
        git(self.root, "switch", "-q", author.branch.removeprefix("refs/heads/"))
        project = 'name = "c61-fixture"\nversion = "0.1.0"\n'
        python = 'requires-python = ">=3.13"\n'
        _write(
            self.root / "pyproject.toml",
            "[project]\n" + project + python + "dependencies = []\n",
        )
        _write(
            self.root / "uv.lock",
            "version = 1\nrevision = 3\n"
            + python
            + "\n[[package]]\n"
            + project
            + 'source = { virtual = "." }\n',
        )
        _write(self.root / "checker.py", f"print({MARKER.decode()!r})\n")
        git(self.root, "add", "checker.py", "pyproject.toml", "uv.lock")
        git(
            self.root,
            "commit",
            "-qm",
            f"[#{self.story}] Add exact dependency-free evidence checker",
        )
        assert git(self.root, "rev-parse", "HEAD^") == self.baseline.commit
        return SourceSnapshot(
            commit=git(self.root, "rev-parse", "HEAD"),
            tree=git(self.root, "rev-parse", "HEAD^{tree}"),
        )

    def managed(self, binding):
        self.command("test", "prepare", self.story, *_coords(binding))
        result = self.command(
            "test", self.story, *_coords(binding), publication=self.publication
        )
        (path,) = [
            Path(loads(line)["receipt"])
            for line in result["evidence"]
            if line.startswith('{"receipt":')
        ]
        receipt = VerificationReceipt.model_validate_json(path.read_bytes())
        assert (receipt.result, receipt.exit_code) == ("passed", 0)
        stdout, stderr = (
            path.with_name(name).read_bytes() for name in ("stdout.log", "stderr.log")
        )
        assert MARKER in stdout
        assert (sha256(stdout).hexdigest(), sha256(stderr).hexdigest()) == (
            receipt.stdout_sha256,
            receipt.stderr_sha256,
        )
        return path, receipt

    def review(self, name, binding, source, implementers):
        # The portable fixture reviewer is distinct under the declared-manual policy.
        folder = self.scratch / name
        reviewer = _person(name)
        response = f"Reviewed {source.base} to {source.head} and observed {MARKER.decode()}. PASS.\n"
        _write(folder / "response.txt", response)
        record = _json(
            folder / "review.json",
            {
                "schema": "aitm.source-review/v1",
                "record_id": name,
                "story": self.story,
                "attempt": binding.attempt,
                "generation": binding.generation,
                "implementations": implementers,
                "source": source.model_dump(mode="json"),
                "reviewer": {
                    "participant": reviewer,
                    "host": "native-fixture",
                    "model": "manual-fixture",
                    "effort": "high",
                    "provenance": "distinct fixture reviewer",
                },
                "reviewed_at": None,
                "verdict": "pass",
                "findings": [],
                "assurance": "declared-manual",
                "adapter_version": "1",
                "responses": [
                    {
                        "path": "response.txt",
                        "digest": sha256(response.encode()).hexdigest(),
                    }
                ],
            },
        )
        identities = _identity_map(folder / "identities.json", *implementers, reviewer)
        return self.command(
            "review",
            "pass",
            "--story",
            self.story,
            "--evidence",
            record,
            "--identity-map",
            identities,
            *_coords(binding),
            publication=self.publication,
        )

    def signoff(self, name, binding, *, unverified=False):
        retro = self.directory / "retro" / f"{name}.md"
        _write(
            self.root / retro,
            f"# {name}\n\nEvidence covers the exact retained work and attributable review.\n",
        )
        args = (
            "signoff",
            "--story",
            self.story,
            "--retro",
            retro,
            "--confidence",
            "4",
            *_coords(binding),
        )
        return (*args, "--unverified") if unverified else args

    def once(self, args):
        completed = self.command(*args, publication=self.publication)
        post = self.published()[:2]
        replay = self.command(*args, publication=self.publication)
        assert replay["operation_id"] == completed["operation_id"]
        assert self.published()[:2] == post
        return completed

    def close_path(self, operation):
        return self.directory / "evidence" / "closeout" / f"{operation}.json"


def _original(walk, author, work, retain):
    receipt_path, receipt = walk.managed(author)
    snapshot, raw, _ = walk.published()
    checked = preflight_policy(walk.installation)
    live = Workspace(walk.installation).require(
        author.scope, author.identity, author.generation, author.session
    )
    basis = qualify_local_candidate(
        walk.installation, binding=live, checked=checked, snapshot=snapshot, raw=raw
    )
    assert (basis.source.head, basis.source.tree) == (work.commit, work.tree)
    assert basis.source.input_manifest == receipt.capture_manifest
    walk.review("original-reviewer", author, basis.source, [_person(AUTHOR, "fixture")])
    walk.promote("review", author)
    held, _ = cli(walk.root, "evidence", "reconcile", walk.story, *_coords(author))
    assert (
        held["local"] == "unavailable"
        and "verified-delivery-required" in held["evidence"]
    ), held
    stopped_raw = walk.published()[1]
    activation, stop = [
        row
        for row in _rows(stopped_raw)
        if row["type"] == "core.review.activated"
        or (row["type"] == CLOCK and row["data"]["to"] == "review-stopped")
    ]
    assert stop["data"]["cause_event_id"] == activation["id"]
    artifacts = {
        path: path.read_bytes()
        for path in (
            receipt_path,
            receipt_path.with_name("stdout.log"),
            receipt_path.with_name("stderr.log"),
            receipt_path.with_name("manifest.json"),
        )
    }
    if not retain:
        receipt_path.unlink()
    signed = walk.command(
        *walk.signoff("original-unverified", author, unverified=True),
        publication=walk.publication,
    )
    snapshot, raw, state = walk.published()
    checkpoint = read_terminal_checkpoint(
        walk.installation,
        checked=preflight_policy(walk.installation),
        snapshot=snapshot,
        story=walk.story,
    )
    assert isinstance(checkpoint, TerminalCheckpoint), checkpoint
    assert (
        checkpoint.pin.work == work
        and checkpoint.pin.implementation_ref == author.branch
    )
    assert checkpoint.receipt.disposition == "unverified"
    assert checkpoint.closure.operation_id == signed["operation_id"]
    assert state.domains["lifecycle"].workflow_state.state_id == "done"
    return checkpoint, raw, artifacts


def _claim(walk, original, old_raw, author, work, shared):
    opened = walk.once(
        (
            "reopen",
            walk.story,
            "--for",
            "evidence",
            "--reason",
            REASON,
            "--session",
            SESSION,
        )
    )
    authority = RecoveryAuthority.model_validate_json(opened["evidence"][0])
    assert authority.origin.work == work != authority.source == walk.baseline
    assert authority.ended_generation == author.generation
    assert authority.attempt == author.attempt
    assert authority.origin.close_digest == original.receipt_digest
    assert authority.origin.plan_digest == original.pin.plan.raw_digest
    assert authority.origin.work_ref == original.pin.implementation_ref
    open_raw = walk.published()[1]
    result = walk.once(
        (
            "bind",
            walk.story,
            "--evidence",
            "--authority",
            authority.authority_id,
            "--session",
            SESSION,
        )
    )
    holder = Binding.model_validate_json(result["evidence"][0])
    snapshot, raw, state = walk.published()
    assert (holder.generation, holder.attempt, holder.recovery_authority) == (
        author.generation + 1,
        author.attempt,
        authority.authority_id,
    )
    assert holder.branch is None and holder.source == walk.baseline
    assert holder.capabilities == authority.allowed
    assert {"proof-reconciliation", "delivery-observation", "signoff"} <= set(
        holder.capabilities
    )
    assert _clocks(open_raw) == _clocks(old_raw)
    bind_rows = _added(open_raw, raw)
    (started,) = [row for row in bind_rows if row["type"] == "core.session.started"]
    assert started["data"]["consumption"]["mode"] == (
        "restore-stopped" if shared else "rerun"
    )
    assert started["data"]["needs_verification"] is not shared
    if shared:
        assert _clocks(raw) == _clocks(old_raw)
    else:
        (clock,) = [row for row in bind_rows if row["type"] == CLOCK]
        assert (
            clock["data"]["cause_event_id"] == started["id"]
            and clock["data"]["to"] == "active"
        )
        assert _clocks(raw)[:-1] == _clocks(old_raw)
    attempt = current_attempt(state)
    assert (attempt.used_millis, attempt.allowance_millis) == (
        original.used_millis,
        original.allowance_millis,
    )
    assert attempt.activity_generations == (
        (author.generation, author.identity),
        (holder.generation, holder.identity),
    )
    (reopen,) = [
        row
        for row in _added(old_raw, open_raw)
        if row["type"] == "core.attempt.reopened"
    ]
    subject = RecoveryVerificationSubject(
        story=walk.story,
        authority_id=authority.authority_id,
        close_event=original.closure.id,
        reopen_event=reopen["id"],
        holder_event=started["id"],
        generation=holder.generation,
        binding=holder.identity,
        work_pin=original.pin,
    )
    assert snapshot.revision == git(walk.root, "rev-parse", PLANNING)
    return authority, holder, subject


def _reconcile(walk, original, holder, work, shared):
    before = walk.published()[:2]
    review_id = "original-reviewer"
    if shared:
        denied, _ = cli(walk.root, "test", walk.story, *_coords(holder))
        assert denied["local"] == "unavailable", denied
        assert "recovery-holder-clock-or-capability-mismatch" in denied["evidence"]
        assert walk.published()[:2] == before
    else:
        ref = original.pin.implementation_ref
        git(walk.root, "update-ref", ref, walk.baseline.commit, work.commit)
        try:
            moved, status = cli(walk.root, "test", walk.story, *_coords(holder))
            assert status != 0 and moved["local"] != "completed", moved
            assert walk.published()[:2] == before
        finally:
            git(walk.root, "update-ref", ref, work.commit, walk.baseline.commit)
        _, receipt = walk.managed(holder)
        snapshot, raw, state = walk.published()
        execution = _added(before[1], raw)
        assert [(row["type"], row["data"].get("phase")) for row in execution] == [
            ("core.execution.recorded", phase)
            for phase in ("prepared", "admitted", "started", "finished")
        ] + [("core.verification.recovery-effective", None)]
        current = qualify_current_recovery_effectiveness(
            walk.installation,
            checked=preflight_policy(walk.installation),
            snapshot=snapshot,
            state=state,
            binding=holder,
        )
        assert isinstance(current, CurrentRecoveryVerificationEffect), current
        assert current.effect.receipt == receipt
        source = CodeReviewSource(
            kind="code",
            repository=original.pin.repository,
            scope=original.pin.target.ref,
            base=walk.baseline.commit,
            head=work.commit,
            tree=work.tree,
            input_manifest=receipt.capture_manifest,
        )
        people = implementation_participants(
            state,
            current_attempt(state),
            original.receipt.generation,
            authority_store=holder.anchor.store_uuid,
        )
        review_id = "recovery-reviewer"
        intake = walk.review(
            review_id, holder, source, [asdict(person) for person in people]
        )
        before = walk.published()[:2]
        (recorded,) = _added(raw, before[1])
        assert (
            recorded["type"] == "core.review.recorded"
            and recorded["operation_id"] == intake["operation_id"]
        )
        assert _clocks(before[1]) == _clocks(raw)
    resolved = walk.once(("evidence", "reconcile", walk.story, *_coords(holder)))
    after = walk.published()[1]
    added = _added(before[1], after)
    assert all(row["operation_id"] == resolved["operation_id"] for row in added)
    if shared:
        (reconstructed,) = added
        assert reconstructed["type"] == "core.review.reconstructed"
        original_activation, original_execution = (
            next(row for row in _rows(before[1]) if row["type"] == kind)
            for kind in ("core.review.activated", "core.verification.local-effective")
        )
        assert reconstructed["data"]["original_activation"] == original_activation["id"]
        assert (
            reconstructed["data"]["execution_id"]
            == original_execution["data"]["execution_id"]
        )
        (original_stop,) = [
            row
            for row in _rows(before[1])
            if row["type"] == CLOCK
            and row["data"].get("cause_event_id") == original_activation["id"]
        ]
        assert reconstructed["data"]["original_stop"] == original_stop["id"]
        assert _clocks(after) == _clocks(before[1])
    else:
        activation, stop = added
        assert (activation["type"], stop["type"]) == ("core.review.activated", CLOCK)
        assert activation["data"]["review_id"] == review_id
        assert (
            stop["data"]["cause_event_id"] == activation["id"]
            and stop["data"]["to"] == "review-stopped"
        )
    return review_id


def _refuse_scope(walk, author, holder, subject, work):
    snapshot, raw, state = walk.published()
    basis = read_recovery_review_basis(
        walk.installation,
        snapshot=snapshot,
        state=state,
        subject=subject,
        before_sequence=state.next_sequence,
    )
    assert isinstance(basis, RecoveryReviewBasis), basis
    intent = DeliveryIntent(
        review=_delivery_review(basis),
        target=subject.work_pin.target,
        previous_target=walk.baseline.commit,
        merge_base=walk.baseline.commit,
        method="fast-forward",
        result=work,
    )
    intent_file = _write(walk.scratch / "managed-intent.json", intent.content)
    refs = walk.refs(author.branch)
    accepted_plan = walk.blob(snapshot, walk.plan)
    checkout_plan = (walk.root / walk.plan).read_bytes()
    _write(walk.root / walk.plan, checkout_plan + b"Unauthorized authored change.\n")
    refusals = (
        (
            ("sync", walk.story, "--path", walk.plan, *_coords(holder)),
            "no authored sync authority",
        ),
        (
            (
                "expand",
                walk.story,
                "--kind",
                "defect",
                "--draft",
                walk.draft,
                "--reason",
                REASON,
                *_coords(holder),
            ),
            "requires the current implementation holder",
        ),
        (
            (
                "deliver",
                "--story",
                walk.story,
                "--managed-intent",
                intent_file,
                *_coords(holder),
            ),
            "requires a current implementation binding",
        ),
    )
    for args, diagnostic in refusals:
        result, status = cli(walk.root, *args)
        assert status != 0 and result["local"] != "completed", (args, result)
        assert any(diagnostic in item for item in result["evidence"]), (args, result)
        assert walk.published()[:2] == (snapshot, raw)
        assert walk.refs(author.branch) == refs
        assert walk.blob(snapshot, walk.plan) == accepted_plan
    _write(walk.root / walk.plan, checkout_plan)
    old, status = cli(walk.root, "test", walk.story, *_coords(author))
    assert status != 0 and old["local"] != "completed", old
    assert walk.published()[:2] == (snapshot, raw) and walk.refs(author.branch) == refs


def _deliver(walk, original, holder, review_id, work):
    deliver = (
        "deliver",
        "--story",
        walk.story,
        "--review",
        review_id,
        "--merge-base",
        walk.baseline.commit,
        "--method",
        "fast-forward",
        *_coords(holder),
    )
    refs = walk.refs(original.pin.implementation_ref)
    initial = walk.published()[:2]
    held, _ = cli(walk.root, *deliver)
    assert held["local"] != "completed", held
    assert (
        walk.published()[:2] == initial
        and walk.refs(original.pin.implementation_ref) == refs
    )
    integrator = walk.scratch / "integrator"
    git(walk.root, "worktree", "add", str(integrator), "trunk")
    git(
        integrator,
        "-c",
        "user.name=C61 integrator",
        "-c",
        "user.email=integrator@example.invalid",
        "merge",
        "--ff-only",
        work.commit,
    )
    reflog = git(walk.root, "reflog", "-1", "--format=%H%x09%gn%x09%gs", TARGET).split(
        "\t"
    )
    assert reflog[:2] == [work.commit, "C61 integrator"] and reflog[2].endswith(
        ": Fast-forward"
    )
    assert walk.published()[:2] == initial
    observed = walk.once(deliver)
    assert walk.refs(original.pin.implementation_ref) == (work.commit, work.commit)
    (recorded,) = _added(initial[1], walk.published()[1])
    assert (recorded["type"], recorded["operation_id"]) == (
        "core.delivery.verified",
        observed["operation_id"],
    )


@pytest.mark.parametrize("shared", [False, True], ids=["local-rerun", "shared-stopped"])
def test_evidence_only_rerun(tmp_path, shared, policy_inputs, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.delenv("PYTHONPATH", raising=False)
    walk = RecoveryWalk(tmp_path, shared, policy_inputs)
    author = walk.pickup()
    work = walk.work(author)
    original, old_raw, artifacts = _original(walk, author, work, retain=shared)
    old_snapshot = walk.published()[0]
    old_paths = (
        original.receipt_path,
        original.receipt.retro,
        walk.plan,
        capsule_path(walk.story, "original-reviewer"),
    )
    run_directory = state_directory(walk.repo) / "verification" / "runs"
    original_runs = set(run_directory.iterdir())
    retained = {path: walk.blob(old_snapshot, path) for path in old_paths}
    assert all(retained.values())
    refs = walk.refs(author.branch)
    authority, holder, subject = _claim(walk, original, old_raw, author, work, shared)
    review_id = _reconcile(walk, original, holder, work, shared)
    assert walk.refs(author.branch) == refs
    _refuse_scope(walk, author, holder, subject, work)
    _deliver(walk, original, holder, review_id, work)
    signed = walk.once(walk.signoff("recovery-delivered", holder))
    final, raw, state = walk.published()
    history = read_recovery_closeouts(
        walk.installation,
        snapshot=final,
        state=state,
        subject=subject,
        before_sequence=state.next_sequence,
    )
    assert isinstance(history, RecoveryCloseoutHistory), history
    assert raw.startswith(old_raw)
    journal_read, *frozen_reads = history.original.reads
    assert (
        journal_read.path == walk.journal
        and journal_read.digest == sha256(raw).hexdigest()
    )
    assert tuple(frozen_reads) == original.reads[1:]
    assert replace(history.original, reads=original.reads) == original
    assert history.delivered.receipt.disposition == "delivered"
    assert (
        history.delivered.closure.operation_id
        == signed["operation_id"]
        != authority.origin.close_operation
    )
    assert walk.published()[:2] == (final, raw)
    assert walk.blob(final, walk.close_path(signed["operation_id"])) is not None
    new_retro = walk.blob(final, history.delivered.receipt.retro)
    assert sha256(new_retro).hexdigest() == history.delivered.receipt.retro_digest
    assert state.domains["lifecycle"].workflow_state.state_id == "done"
    assert {path: walk.blob(final, path) for path in old_paths} == retained
    assert walk.refs(author.branch) == (work.commit, work.commit)
    clocks = _clocks(raw)
    if shared:
        assert clocks == _clocks(old_raw)
        assert set(run_directory.iterdir()) == original_runs
    else:
        assert len(set(run_directory.iterdir()) - original_runs) == 1
        assert clocks[:-3] == _clocks(old_raw)
        assert [loads(row)["data"]["to"] for row in clocks[-3:]] == [
            "active",
            "review-stopped",
            "terminal-closed",
        ]
    for path, content in artifacts.items():
        if not shared and path.name == "receipt.json":
            assert not path.exists()
        else:
            assert path.read_bytes() == content
