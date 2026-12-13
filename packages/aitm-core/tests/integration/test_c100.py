"""Cold installed proof of a configured hosted code story."""

import os
from dataclasses import dataclass
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from zipfile import ZipFile

from aitm_core.cli.delivery_source import DeliverySourceResult
from aitm_core.delivery.intent import DeliveryClaim
from aitm_core.delivery.record import read_delivery_proof
from aitm_core.documents import canonicalize
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.managed.incarnations import IncarnationRecord, ResourceKey, _slot_root
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.common import CommandResult
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.evidence import (
    CandidateAdmissionEvidence,
    DeliveryAdmitted,
    DeliveryVerified,
    ReviewRecorded,
)
from aitm_core.models.lifecycle import DocumentAcceptance, WorkflowObservation
from aitm_core.models.source_review import SourceReviewRecord
from aitm_core.relationships import EventContext
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.rules.trips import _append, current_attempt, expansion_child
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.signoff import CloseReceipt
from aitm_core.store.backend import Snapshot
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from aitm_core.verification.guards import latest_managed_pre_push
from aitm_core.verification.receipts import VerificationReceipt
from aitm_core.verification.review_equivalence import EquivalenceResult
from tests.integration.test_c01 import installed as installed
from tests.integration.test_c01 import installed_env, invoke
from tests.integration.test_c08 import (
    CODE_REMOTE,
    PLANNING_REMOTE,
    commit_file,
    git,
    identify,
)
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c61 import _identity_map, _person
from tests.integration.test_core_walk import FixturePolicy, _isolated_git
from tests.integration.test_local_pickup import BRANCH, JOURNAL, PLAN, STORY
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.c100_host import Host
from tests.unit.test_c15 import graduated

RELEASE = "refs/heads/c100-release"
PROVIDER = "c100-fixture"
SUPPORT = Path(__file__).resolve().parents[1] / "support"


@dataclass(frozen=True)
class Response:
    status: int
    payload: dict

    def completed(self):
        assert self.status == 0, self
        assert self.payload.get("result", self.payload)["local"] == "completed", self
        return self.payload


@dataclass(frozen=True)
class Checkpoint:
    snapshot: Snapshot
    raw: bytes
    folded: StoryState

    def facts(self, kind):
        return [
            row
            for line in self.raw.splitlines()
            if (row := loads(line))["type"] == kind
        ]

    @property
    def phase(self):
        return self.folded.domains["lifecycle"].workflow_state.state_id

    @property
    def attempt(self):
        return current_attempt(self.folded)


@dataclass(frozen=True)
class Case:
    root: Path
    code: Path
    planning: Path
    executable: Path
    env: dict[str, str]
    state_file: Path
    lease: Binding
    base: SourceSnapshot

    @property
    def scope(self):
        return (
            "--binding",
            self.lease.identity,
            "--generation",
            self.lease.generation,
            "--session",
            self.lease.session,
        )

    def run(self, *args):
        return run(self.root, self.executable, self.env, *args)

    def state(self):
        repo = Repository(self.root, PLANNING)
        revision = git(self.planning, "rev-parse", PLANNING)
        snapshot = repo.read_tree(revision)
        raw = repo.read_blobs(snapshot.tree, (JOURNAL,))[JOURNAL]
        return Checkpoint(
            snapshot, raw, fold(raw.splitlines(keepends=True), core_reducers())
        )

    def managed(self, route, *args):
        return self.run(
            "managed",
            f"pr-{route}",
            STORY,
            *self.scope,
            "--pull-request",
            STORY,
            "--incarnation",
            "c100-work-incarnation",
            *args,
        )

    def update(self, **changes):
        self.state_file.write_text(
            dumps({**loads(self.state_file.read_bytes()), **changes})
        )

    def publish_ci(self, source, base, tested, outcome):
        state = loads(self.state_file.read_bytes())
        record = {
            "repository": state["target"]["repository"],
            "pull_request": STORY,
            "target": RELEASE,
            "base": base.commit,
            "source": source.model_dump(mode="json"),
            "tested": tested.model_dump(mode="json"),
            "outcome": outcome,
        }
        self.update(hosted=record, tested=tested.model_dump(mode="json"))

    def broker(self):
        path = self.state_file.with_name("c100-broker.json")
        return loads(path.read_bytes()) if path.exists() else {}

    def retained_incarnation(self, at):
        target = loads(self.state_file.read_bytes())["target"]
        key = ResourceKey(story=STORY, repository=target["repository"], role="working")
        repo = Repository(self.root, PLANNING)
        paths = repo.scoped_tree_path_names(at.snapshot.tree, _slot_root(key))
        contents = repo.read_blobs(at.snapshot.tree, paths)
        revisions = [
            IncarnationRecord.model_validate_json(raw)
            for path, raw in contents.items()
            if path.endswith(".json") and "/revision-" in path
        ]
        return max(revisions, key=lambda row: row.revision)


def run(root, executable, env, *args):
    process = invoke(executable, "--json", *map(str, args), cwd=root, env=env)
    assert process.stdout, (args, process.stderr)
    payload = loads(process.stdout)
    if args[0] == "managed":
        assert payload["schema"] == "aitm.managed-operation-result/v1", (args, payload)
        assert (
            payload["operation"] == f"core.managed.{args[1].replace('pr-', 'pr.', 1)}"
        )
    assert CommandResult.model_validate_json(dumps(payload.get("result", payload)))
    return Response(process.returncode, payload)


def install_extension(work, bin_dir):
    wheel = work / "c100_fixture-1.0.0-py3-none-any.whl"
    metadata = "c100_fixture-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        for module in ("c100_fixture", "c100_host"):
            archive.write(SUPPORT / f"{module}.py", f"{module}.py")
        archive.writestr(
            f"{metadata}/METADATA",
            "Metadata-Version: 2.1\nName: c100-fixture\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{metadata}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{metadata}/entry_points.txt",
            "[aitm.extensions]\nc100-fixture = c100_fixture:manifest\n",
        )
        archive.writestr(f"{metadata}/RECORD", "")
    result = invoke(
        "uv",
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--python",
        bin_dir / "python",
        wheel,
        cwd=work,
    )
    assert result.returncode == 0, result.stderr


def build_case(installed, tmp_path, monkeypatch, policy_inputs):
    _isolated_git(monkeypatch)
    _, bin_dir = installed
    env = installed_env(bin_dir)
    env.update(PATH=os.pathsep.join((env["PATH"], os.environ["PATH"])), UV_OFFLINE="1")
    root = tmp_path / "work"
    root.mkdir()
    git(root, "init", "-q", "-b", "trunk")
    identify(root)
    git(root, "commit", "--allow-empty", "-qm", "Start disposable code")
    code = tmp_path / "code.git"
    planning = tmp_path / "planning.git"
    for name, bare in ((CODE_REMOTE, code), (PLANNING_REMOTE, planning)):
        git(root, "init", "-q", "--bare", str(bare))
        git(root, "remote", "add", name, str(bare))
    git(root, "push", "-q", CODE_REMOTE, f"{DEFAULT}:{DEFAULT}")
    Path(policy_inputs[-1]).write_text(
        FixturePolicy("ordinary", Path(policy_inputs[1])).profile
    )
    executable = bin_dir / "aitm"
    bootstrap = (
        "init",
        "--default-branch",
        "trunk",
        "--planning-branch",
        PLANNING.removeprefix("refs/heads/"),
        "--code-remote",
        CODE_REMOTE,
        "--planning-remote",
        PLANNING_REMOTE,
        *policy_inputs,
    )
    proposal = run(root, executable, env, *bootstrap)
    assert proposal.payload["publication"] == "pending", proposal
    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Adopt exact installed bootstrap policy")
    git(root, "push", "-q", CODE_REMOTE, f"{DEFAULT}:{DEFAULT}")
    run(root, executable, env, *bootstrap).completed()
    config = root / ".aitm.toml"
    commit_file(
        root,
        ".aitm.toml",
        config.read_bytes()
        .replace(b'mode = "advisory"', b'mode = "enforce"')
        .replace(b'githost = "none"', b'githost = "c100-fixture"')
        .replace(b"enabled = []", b'enabled = ["c100-fixture"]')
        .replace(b'command = "uv run pytest"', b'command = "uv run python checker.py"')
        .replace(b'prepare_network = "deny"', b'prepare_network = "allow"'),
    )
    git(root, "push", "-q", CODE_REMOTE, f"{DEFAULT}:{DEFAULT}", f"{DEFAULT}:{RELEASE}")
    installation, _ = _active_installation(Repository(root, PLANNING))
    repo = installation.repository
    checked = preflight_policy(installation)
    assert checked.policy is not None and checked.views.shared.status == "verified"
    policy = checked.policy
    base = SourceSnapshot(commit=policy.revision, tree=policy.tree)
    target = {"repository": installation.code_repository, "ref": RELEASE}
    row = loads(graduated())
    row["data"].update(
        issue=f"local-{STORY}",
        initial_state=WorkflowObservation(
            workflow_id="delivery",
            revision=policy.workflow.digest,
            state_id="plan",
            label="Plan",
        ).model_dump(mode="json"),
        delivery_target=target,
    )
    initial = dumps(row).encode() + b"\n"
    document = (
        f"---\nschema: aitm.doc/v1\nstory: {STORY}\nrole: plan\n"
        f"source: source:{base.commit}:{base.tree}\n---\nRun the configured hosted fixture.\n"
    ).encode()
    pinned = canonicalize(document, DocumentSchema())
    accepted = DocumentAcceptance(
        role="plan",
        path=PLAN,
        canonical_version=pinned.schema_version,
        canonical_digest=pinned.canonical_sha256,
        raw_digest=pinned.raw_sha256,
        policy_digest=policy.source.digest,
        source_planning_sha=checked.views.planning.observed_commit,
        review_refs=("fixture-isolated-accepted-plan",),
        levels=("sar",),
        plan_generation=1,
    )
    records = _append(
        EventContext("c100-fixture-seed", OWNER, STAMP, policy.source.digest),
        fold([initial], core_reducers()),
        initial,
        [("core.doc.accepted", accepted, "accepted")],
    )
    journal = initial + b"\n".join(records.records) + b"\n"
    seed = tmp_path / "seed"
    git(
        root,
        "clone",
        "-q",
        "-b",
        PLANNING.removeprefix("refs/heads/"),
        str(planning),
        str(seed),
    )
    identify(seed)
    commit_file(seed, JOURNAL, journal)
    commit_file(seed, PLAN, document)
    git(seed, "push", "-q", "origin", f"HEAD:{PLANNING}")
    preflight_policy(installation)
    path = root / PLAN
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(document)
    plan_binding = Binding.model_validate_json(
        run(
            root,
            executable,
            env,
            "bind",
            STORY,
            "--session",
            "c100-planner",
            "--path",
            PLAN,
        ).completed()["evidence"][0]
    )
    run(
        root,
        executable,
        env,
        "unbind",
        STORY,
        "--binding",
        plan_binding.identity,
        "--generation",
        plan_binding.generation,
        "--session",
        plan_binding.session,
    ).completed()
    response = run(
        root,
        executable,
        env,
        "bind",
        STORY,
        "--implementation",
        "--attempt",
        "c100-attempt",
        "--session",
        "c100-author",
        "--session-namespace",
        "fixture",
        "--session-provider",
        "author",
        "--branch",
        BRANCH,
        "--branch-mode",
        "create",
        "--commit",
        base.commit,
        "--tree",
        base.tree,
        "--path",
        PLAN,
    ).completed()
    lease = Binding.model_validate_json(response["evidence"][0])
    state_file = repo.common_directory() / "c100-scope.json"
    state_file.write_text(
        dumps(
            {
                "story": STORY,
                "binding": lease.identity,
                "generation": lease.generation,
                "session": lease.session,
                "attempt": lease.attempt,
                "source_ref": BRANCH,
                "target": target,
                "initial": base.model_dump(mode="json"),
                "code_remote": str(code),
            }
        )
    )
    return Case(root, code, planning, executable, env, state_file, lease, base)


def test_installed_configured_hosted_rework_and_closeout(
    installed, tmp_path, monkeypatch, policy_inputs
):
    case = build_case(installed, tmp_path, monkeypatch, policy_inputs)
    pick_up_managed(case, installed)
    admitted, execution, first = first_review_admission(case)
    approved, active, passed_capsule, final = review_and_rework(
        case, admitted, execution, first
    )
    refresh_and_signoff(case, approved, active, passed_capsule, final)

    done = case.state()
    response = invoke(
        case.executable,
        "--json",
        "evidence",
        "delivery-source",
        str(STORY),
        cwd=case.root,
        env=case.env,
    )
    assert response.returncode == 0, response
    readback = DeliverySourceResult.model_validate_json(response.stdout)
    inventory = readback.inventory
    assert inventory.lifecycle_state == "done"
    assert inventory.commit == readback.terminal_publication_commit
    assert inventory.missing == ("backlog", "ready")
    assert inventory.external_qualification == "unverified"
    assert inventory.terminal is not None
    assert inventory.terminal.event == done.facts("core.state.changed")[-1]["id"]


def pick_up_managed(case, installed):
    initial = case.state()
    absent = case.run("managed", "pickup", STORY, *case.scope)
    assert absent.status == 5, absent
    assert case.state().snapshot == initial.snapshot
    assert not case.broker()

    # Losing the draft acknowledgement must never begin a Dev attempt or resend.
    install_extension(*installed)
    Host(case.state_file.with_name("c100-broker.json"), case.code).arm_draft_ack_loss()
    pending = case.run("managed", "pickup", STORY, *case.scope)
    assert pending.status == 5, pending
    awaiting = case.state()
    assert awaiting.phase == "plan" and awaiting.attempt is None
    assert awaiting.raw == initial.raw and not awaiting.facts(
        "core.attempt.clock.changed"
    )
    sent = case.broker()["provision"]
    assert {row["effect"] for row in sent.values()} == {"branch", "draft"}, pending
    assert len(sent) == 2
    reserved = case.retained_incarnation(awaiting)
    assert reserved.branch.state == "settled" and reserved.draft.state == "sent"
    assert sent[reserved.draft.dispatch]["drafts"] == [str(STORY)]
    assert (
        sent[reserved.draft.dispatch]["incarnation"]["identity"]
        == reserved.incarnation.identity
    )

    picked_up = case.run("managed", "pickup", STORY, *case.scope)
    picked_up.completed()
    opened = case.state()
    assert opened.phase == "dev"
    assert opened.attempt.started.attempt == case.lease.attempt
    assert len(opened.facts("core.attempt.clock.changed")) == 1
    recovered = case.retained_incarnation(opened)
    assert recovered.draft.state == "settled"
    assert recovered.draft.proof.dispatch == reserved.draft.dispatch
    assert case.broker()["provision"] == sent
    adopt_managed_custody(case, installed[1])


def first_review_admission(case):
    git(case.root, "switch", "-q", BRANCH.removeprefix("refs/heads/"))
    original = configure_checker(case)
    pre_push(case)
    first = make_source(case, "first.txt", b"incorrect fixture implementation\n")
    before_push = case.broker()["ordered"]
    stale = push_source(case, first, "c100-first-push")
    assert stale.status == 1, stale
    assert stale.payload["detail"]["reason"] == "source-push-candidate-stale", stale
    assert case.broker()["ordered"] == before_push
    assert git(case.code, "rev-parse", BRANCH) == case.base.commit
    assert original != first

    execution = pre_push(case)
    pushed = push_source(case, first, "c100-first-push").completed()
    assert pushed["detail"]["source"] == first.model_dump(mode="json")
    assert git(case.code, "rev-parse", BRANCH) == first.commit

    tested = merge_candidate(case, case.base, first, "First candidate")
    for mode, code in (("absent", 5), ("foreign", 2)):
        case.update(mode=mode)
        before = case.state()
        refusal = case.run("promote", STORY, *case.scope)
        assert refusal.status == code, refusal
        assert case.state() == before
    case.update(mode="exact")

    for outcome, reason in (
        ("pending", "unavailable:hosted-verification-pending"),
        ("failed", "blocked:hosted-verification-failed-or-stale"),
    ):
        case.publish_ci(first, case.base, tested, outcome)
        before = case.state()
        refused = case.run("promote", STORY, *case.scope)
        assert refused.status == 1, refused
        after = case.state()
        assert after.raw == before.raw and after.phase == "dev"
        receipt = operation_receipt(case, after, refused)
        assert any(
            guard["guard"] == "core.dev.review-candidate-current"
            and guard["ok"] is False
            and guard["code"] == reason
            for guard in receipt["guards"]
        ), receipt
    case.publish_ci(first, case.base, tested, "passed")
    case.run("promote", STORY, *case.scope).completed()
    admitted = case.state()
    assert admitted.phase == "review"
    facts = admitted.facts("core.guard.evaluated")
    admissions = [
        row["data"]["candidate_admission"]
        for row in facts
        if "candidate_admission" in row["data"]
    ]
    assert admissions and all(
        item["execution_proof"] == execution.proof
        and item["hosted_tested"] == tested.model_dump(mode="json")
        for item in admissions
    )
    return admitted, execution, first


def review_and_rework(case, admitted, execution, first):
    write_review(case, admitted, execution, first, "c100-changes", "changes", "open")
    changed = case.state()
    first_capsule = retained_capsule(case, changed, "c100-changes")
    finding = {
        "finding_id": "first-result-wrong",
        "required": True,
        "disposition": "open",
    }
    seen = case.managed("observe", "--fields", '["review"]').completed()["detail"]
    assert seen["review"] == "pending"
    assert seen["independent_review"]["review_id"] == "c100-changes"
    assert seen["independent_review"]["findings"] == [finding]
    assert seen["independent_review"]["projection"] == "pending"
    assert parse_review(changed, "c100-changes", first_capsule)["findings"] == [finding]
    assert not changed.facts("core.review.activated")

    demotion = case.run("demote", STORY, *case.scope).completed()
    rework = case.state()
    (rework_guard,) = [
        row["data"]
        for row in rework.facts("core.guard.evaluated")
        if row["operation_id"] == demotion["operation_id"]
        and row["data"]["guard"] == "core.review.rework-authorized"
    ]
    assert (
        rework_guard["ok"]
        and rework_guard["reason"] == "Changes requested in c100-changes."
    )
    assert expansion_child(rework.folded, case.lease.attempt) is None
    assert rework.facts("core.expansion.reserved") == changed.facts(
        "core.expansion.reserved"
    )
    assert rework.phase == "dev"
    assert rework.attempt.started == changed.attempt.started
    assert rework.attempt.generation == changed.attempt.generation
    assert rework.attempt.clock_mode == "active"
    assert rework.attempt.used_millis >= changed.attempt.used_millis
    assert rework.facts("core.attempt.clock.changed") == changed.facts(
        "core.attempt.clock.changed"
    )
    assert retained_capsule(case, rework, "c100-changes") == first_capsule

    final = make_source(case, "first.txt", b"correct fixture implementation\n")
    final_execution = pre_push(case)
    push_source(case, final, "c100-revised-push").completed()
    final_tested = merge_candidate(case, case.base, final, "Second candidate")
    case.update(tested=final_tested.model_dump(mode="json"))
    earlier_ci = case.run("promote", STORY, *case.scope)
    assert earlier_ci.status == 1, earlier_ci
    still_dev = case.state()
    assert still_dev.phase == "dev"
    assert not still_dev.facts("core.review.activated")
    assert any(
        guard["code"] == "blocked:hosted-verification-failed-or-stale"
        for guard in operation_receipt(case, still_dev, earlier_ci)["guards"]
    )
    case.publish_ci(final, case.base, final_tested, "passed")
    case.run("promote", STORY, *case.scope).completed()
    second = case.state()
    write_review(case, second, final_execution, final, "c100-pass", "pass", "resolved")
    approved = case.state()
    (active,) = approved.facts("core.review.activated")
    passed_capsule = retained_capsule(case, approved, "c100-pass")
    assert active["data"]["review_id"] == "c100-pass"
    assert (
        active["data"]["candidate_admission"]["execution_proof"]
        == final_execution.proof
    )
    assert approved.attempt.clock_mode == "review-stopped"
    assert (
        approved.facts("core.attempt.clock.changed")[-1]["data"]["cause_event_id"]
        == active["id"]
    )
    assert retained_capsule(case, approved, "c100-changes") == first_capsule
    assert parse_review(approved, "c100-pass", passed_capsule)["findings"] == [
        finding | {"disposition": "resolved"}
    ]
    return approved, active, passed_capsule, final


def ready_and_advance(case, approved, final):
    # Establish readiness against the original exact CI/review first. Ready
    # status survives an ordinary advance of the same literal target, so the
    # later stale-CI merge sees a genuinely ready PR and must still hold.
    case.update(ready="c100-ready", merge="c100-merge")
    ready = case.managed("ready", "--operation-id", "c100-ready").completed()
    assert ready["detail"]["draft"] is False
    assert case.state().raw == approved.raw
    advanced = advance_target(case)
    assert advanced != case.base
    assert snapshot(case.code, RELEASE) == advanced
    tested = merge_candidate(case, advanced, final, "Refreshed exact merge")
    case.update(tested=tested.model_dump(mode="json"))
    return advanced, tested


def publish_merge_candidate(case, final, advanced, tested):
    case.publish_ci(final, advanced, tested, "passed")
    git(
        case.root,
        "push",
        "-q",
        CODE_REMOTE,
        f"{tested.commit}:refs/heads/c100-fixture-merge-object",
    )


def refresh_and_signoff(case, approved, active, passed_capsule, final):
    advanced, tested = ready_and_advance(case, approved, final)
    refreshed = case.managed("refresh-target").completed()["detail"]
    assert refreshed["status"] == "retained"
    assert (refreshed["previous_base"], refreshed["current_base"]) == (
        case.base.commit,
        advanced.commit,
    )
    assert (refreshed["review_id"], refreshed["activation_event"]) == (
        "c100-pass",
        active["id"],
    )
    after_refresh = case.state()
    assert after_refresh.raw == approved.raw
    proof_path = refreshed["proof_ref"]
    refresh_bytes = git(
        case.planning, "show", f"{after_refresh.snapshot.revision}:{proof_path}"
    ).encode()
    refresh_proof = EquivalenceResult.model_validate_json(refresh_bytes)
    assert refresh_proof.status == "target-tip-equivalent"
    assert (
        refresh_proof.invalidated_admission
        == CandidateAdmissionEvidence.model_validate_json(
            dumps(active["data"]["candidate_admission"])
        )
    )
    ownership_path = _record_path(
        f"c100-fixture.refresh:{sha256(refresh_bytes).hexdigest()}"
    )
    operation = loads(
        git(
            case.planning, "show", f"{after_refresh.snapshot.revision}:{ownership_path}"
        )
    )
    assert operation["command"]["local"] == "completed"
    assert operation["authorization"]["extension"] == {
        "name": PROVIDER,
        "version": "1.0.0",
    }
    assert operation["authorization"]["owned_paths"] == [proof_path]
    assert retained_capsule(case, after_refresh, "c100-pass") == passed_capsule
    assert case.managed("refresh-target").completed()["detail"] == refreshed
    assert case.state() == after_refresh

    before_merge = case.broker()["ordered"]
    stale_ci = case.managed(
        "merge",
        "--operation-id",
        "c100-merge",
        "--method",
        "merge",
        "--head",
        tested.commit,
        "--tree",
        tested.tree,
    )
    assert stale_ci.status == 1, stale_ci
    assert stale_ci.payload["detail"]["reason"] == "hosted-verification-failed-or-stale"
    assert case.broker()["ordered"] == before_merge
    assert case.state().raw == approved.raw

    publish_merge_candidate(case, final, advanced, tested)
    merged = case.managed(
        "merge",
        "--operation-id",
        "c100-merge",
        "--method",
        "merge",
        "--head",
        tested.commit,
        "--tree",
        tested.tree,
    ).completed()
    assert merged["detail"]["status"] == "verified"
    assert merged["detail"]["result"] == tested.model_dump(mode="json")
    assert snapshot(case.code, RELEASE) == tested
    assert git(case.code, "show", "-s", "--format=%P", tested.commit).split() == [
        advanced.commit,
        final.commit,
    ]
    landed = case.state()
    (admission_event,) = landed.facts("core.delivery.admitted")
    (delivery_event,) = landed.facts("core.delivery.verified")
    fact = DeliveryAdmitted.model_validate_json(dumps(admission_event["data"]))
    raw_claim = git(case.planning, "show", f"{landed.snapshot.revision}:{fact.path}")
    claim = DeliveryClaim.model_validate_json(raw_claim)
    assert claim.digest == fact.claim
    sends = case.broker()["ordered"].values()
    (sent_merge,) = [row for row in sends if row["send"]["request"]["route"] == "merge"]
    assert claim.hosted.dispatch == sent_merge["send"]["dispatch"]
    assert claim.digest == sent_merge["send"]["delivery_claim"]
    assert (
        claim.hosted.pull_request == STORY
        and claim.hosted.incarnation == "c100-work-incarnation"
    )
    retained = DeliveryVerified.model_validate_json(dumps(delivery_event["data"]))
    proof = read_delivery_proof(
        git(
            case.planning,
            "show",
            f"{landed.snapshot.revision}:{retained.proof_refs[0]}",
        ).encode(),
        retained,
    )
    assert proof.result == tested and proof.ordered_parents == (
        advanced.commit,
        final.commit,
    )
    assert proof.review.activation_event == active["id"]
    assert proof.application.equivalence == refresh_proof
    assert proof.application.ci.candidate.tested == tested
    assert retained_capsule(case, landed, "c100-pass") == passed_capsule
    reconciled = case.run("evidence", "reconcile", STORY, *case.scope).completed()
    assert f"Exact retained delivery {proof.digest}." in reconciled["evidence"]
    assert case.state() == landed

    retro = Path(JOURNAL).parent / "retro" / "c100.md"
    (case.root / retro).parent.mkdir(parents=True)
    (case.root / retro).write_text(
        "# C100 retrospective\n\nThe retained finding was resolved, the refreshed CI passed, "
        "and the exact verified hosted result was delivered.\n"
    )
    signed = case.run(
        "signoff",
        "--story",
        STORY,
        "--retro",
        retro,
        "--confidence",
        4,
        *case.scope,
    ).completed()
    done = case.state()
    assert signed["publication"] == "verified" and done.phase == "done"
    assert done.attempt.closed and done.attempt.started.attempt == case.lease.attempt
    (terminal,) = done.facts("core.attempt.closed")
    assert terminal["operation_id"] == signed["operation_id"]
    assert done.facts("core.delivery.verified") == [delivery_event]
    close_path = (
        Path(JOURNAL).parent
        / "evidence"
        / "closeout"
        / f"{signed['operation_id']}.json"
    )
    close = CloseReceipt.model_validate_json(
        git(case.planning, "show", f"{done.snapshot.revision}:{close_path}")
    )
    assert close.disposition == "delivered" and close.delivery_digest == proof.digest
    assert close.author.session == case.lease.session
    assert f"delivery:{delivery_event['id']}" in close.proof_refs
    assert close.retro_digest == sha256((case.root / retro).read_bytes()).hexdigest()


def advance_target(case):
    target = case.root.parent / "advance"
    git(
        case.root,
        "clone",
        "-q",
        "-b",
        RELEASE.removeprefix("refs/heads/"),
        str(case.code),
        str(target),
    )
    identify(target)
    commit_file(target, "target-only.txt", b"independent target advance\n")
    git(target, "push", "-q", "origin", f"HEAD:{RELEASE}")
    result = snapshot(target)
    git(
        case.root,
        "fetch",
        "-q",
        CODE_REMOTE,
        f"{RELEASE}:refs/remotes/{CODE_REMOTE}/c100-release",
    )
    return result


def parse_review(at, identity, raw):
    (fact,) = [
        row["data"]
        for row in at.facts("core.review.recorded")
        if row["data"]["review_id"] == identity
    ]
    capsule = read_capsule(
        raw.encode(), ReviewRecorded.model_validate_json(dumps(fact)), story=STORY
    )
    return SourceReviewRecord.model_validate_json(capsule.record).model_dump(
        mode="json"
    )


def retained_capsule(case, at, review):
    path = capsule_path(STORY, review)
    return git(case.planning, "show", f"{at.snapshot.revision}:{path}")


def write_review(case, at, execution, source, identity, verdict, disposition):
    assert at.phase == "review"
    directory = case.root.parent / identity
    directory.mkdir()
    reviewer = _person(identity)
    author = _person(case.lease.session, "author")
    response = f"Observed installed checks for {source.commit}; finding {disposition}.\n".encode()
    (directory / "response.txt").write_bytes(response)
    record = directory / "review.json"
    record.write_text(
        dumps(
            {
                "schema": "aitm.source-review/v1",
                "record_id": identity,
                "story": STORY,
                "attempt": case.lease.attempt,
                "generation": case.lease.generation,
                "implementations": [author],
                "source": {
                    "kind": "code",
                    "repository": loads(case.state_file.read_bytes())["target"][
                        "repository"
                    ],
                    "scope": RELEASE,
                    "base": case.base.commit,
                    "head": source.commit,
                    "tree": source.tree,
                    "input_manifest": execution.candidate.capture_manifest,
                },
                "reviewer": {
                    "participant": reviewer,
                    "host": "native-fixture",
                    "model": "manual-fixture",
                    "effort": "high",
                    "provenance": "distinct C100 fixture reviewer",
                },
                "reviewed_at": None,
                "verdict": verdict,
                "findings": [
                    {
                        "finding_id": "first-result-wrong",
                        "required": True,
                        "disposition": disposition,
                    }
                ]
                if disposition is not None
                else [],
                "assurance": "declared-manual",
                "adapter_version": "1",
                "responses": [
                    {"path": "response.txt", "digest": sha256(response).hexdigest()}
                ],
            }
        )
    )
    identities = _identity_map(directory / "identities.json", author, reviewer)
    result = case.run(
        "review",
        verdict,
        "--story",
        STORY,
        "--evidence",
        record,
        "--identity-map",
        identities,
        *case.scope,
    )
    assert result.status == 0, result


def adopt_managed_custody(case, bin_dir):
    # The provider grants the scoped C81 handoff. C89's installed operations
    # subsequently require this independently published record and actual lease.
    script = """
from pathlib import Path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from c100_fixture import factory
installation, _ = _active_installation(Repository(Path.cwd(), "refs/heads/records"))
runtime = factory(installation, preflight_policy(installation).policy)
record = runtime.managed.rebind(runtime.resource.key, runtime.provisioner(), runtime.custody())
assert record.custody == runtime.custody() and record.draft.state == "settled"
"""
    result = invoke(bin_dir / "python", "-I", "-c", script, cwd=case.root, env=case.env)
    assert result.returncode == 0, result.stdout + result.stderr


def configure_checker(case):
    project = 'name = "c100-checker"\nversion = "0.1.0"\n'
    python = 'requires-python = ">=3.13"\n'
    files = {
        "checker.py": 'print("c100 exact offline verification")\n',
        "pyproject.toml": "[project]\n" + project + python + "dependencies = []\n",
        "uv.lock": "version = 1\nrevision = 3\n"
        + python
        + "\n[[package]]\n"
        + project
        + 'source = { virtual = "." }\n',
    }
    for name, content in files.items():
        (case.root / name).write_text(content)
    git(case.root, "add", *files)
    git(case.root, "commit", "-qm", f"[#{STORY}] Install dependency-free exact checker")
    return snapshot(case.root)


def snapshot(path, ref="HEAD"):
    commit = git(path, "rev-parse", ref)
    return SourceSnapshot(
        commit=commit, tree=git(path, "rev-parse", f"{commit}^{{tree}}")
    )


def make_source(case, path, content):
    (case.root / path).write_bytes(content)
    git(case.root, "add", path)
    git(case.root, "commit", "-qm", f"[#{STORY}] Revise {path}")
    return snapshot(case.root)


def pre_push(case):
    case.run("test", "prepare", STORY, *case.scope).completed()
    result = case.run("test", STORY, *case.scope).completed()
    (receipt_path,) = (
        Path(loads(item)["receipt"])
        for item in result["evidence"]
        if item.startswith('{"receipt":')
    )
    receipt = VerificationReceipt.model_validate_json(receipt_path.read_bytes())
    assert receipt.result == "passed"
    assert receipt.source == snapshot(case.root)
    assert (
        b"c100 exact offline verification"
        in receipt_path.with_name("stdout.log").read_bytes()
    )
    checked = case.state()
    execution = latest_managed_pre_push(checked.attempt)
    assert execution.proof == receipt.proof and execution.outcome == "passed"
    return execution


def push_source(case, desired, identity):
    case.update(push=identity)
    git(
        case.root,
        "push",
        "-q",
        CODE_REMOTE,
        f"{desired.commit}:refs/heads/c100-fixture-material",
    )
    return case.managed(
        "push",
        "--operation-id",
        identity,
        "--head",
        desired.commit,
        "--tree",
        desired.tree,
    )


def merge_candidate(case, base, source, message):
    tree = git(
        case.root, "merge-tree", "--write-tree", base.commit, source.commit
    ).splitlines()[0]
    commit = git(
        case.root,
        "commit-tree",
        tree,
        "-p",
        base.commit,
        "-p",
        source.commit,
        "-m",
        message,
    )
    return SourceSnapshot(commit=commit, tree=tree)


def operation_receipt(case, at, response):
    identity = response.payload["operation_id"]
    path = _record_path(identity)
    # Refused operations retain a local diagnostic. Its receipt does not
    # confer any planning authority, so examine the shared story separately.
    repo = Repository(case.root, PLANNING)
    local = repo.tip()
    assert repo.is_ancestor(at.snapshot.revision, local.revision), response
    raw = repo.read_blobs(local.tree, (path,))[path]
    assert raw is not None, response
    return loads(raw)
