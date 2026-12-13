"""Installed transport parity and recovery for one exact hosted delivery."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from os import close, openpty, read, set_blocking
from pathlib import Path
from re import fullmatch
from shutil import copytree
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

from aitm_core.cli.managed_catalog import MANAGED_OPERATIONS
from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent
from aitm_core.delivery.record import read_delivery_proof
from aitm_core.machine.delivery_fence import admit_after_delivery_observation
from aitm_core.machine.profile import load_profile
from aitm_core.managed.incarnations import IncarnationRecord
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import DeliveryAdmitted, DeliveryVerified
from aitm_core.models.identity import FrozenFinalization
from aitm_core.models.lifecycle import DeliveryTarget
from aitm_core.models.operations import (
    FinalizationIntent,
    OperationOwner,
    PreflightOutcome,
)
from aitm_core.pivots import HumanContext, pivot
from aitm_core.relationships import read_graph
from aitm_core.rules.expansion import (
    EXPANSION_FINALIZER,
    ExpansionAuthority,
    reserve_expansion,
    resolve_expansion,
)
from aitm_core.services import expansion_graduation, preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.signoff import CloseReceipt
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from tests.integration.test_c01 import installed as installed
from tests.integration.test_c01 import invoke
from tests.integration.test_c08 import git
from tests.integration.test_c22 import OWNER
from tests.integration.test_c100 import (
    BRANCH,
    CODE_REMOTE,
    JOURNAL,
    PLANNING,
    RELEASE,
    STORY,
    Response,
    adopt_managed_custody,
    build_case,
    configure_checker,
    install_extension,
    merge_candidate,
    pre_push,
    publish_merge_candidate,
    push_source,
    ready_and_advance,
    retained_capsule,
    run,
    snapshot,
    write_review,
)
from tests.integration.test_c100 import policy_inputs as policy_inputs
from tests.support.c100_host import Host
from tests.support.c101_mcp_client import open_mcp
from tests.support.c101_mcp_stdio import PROTOCOL_VERSION, TOOL_NAME
from tests.support.c101_planning_fault import planning_ack_fault

RECOVER = "core.managed.pr.reconcile"
MERGE = "c100-merge"
REVIEW = "c101-pass"
FENCED = "verified-delivery-mutation-fenced"
PIVOT_REASON = "Human fixture asks to pivot"
PIVOT_SCOPE = "Replace fixture scope"


def phase(label):
    print(f"C101 {label}", flush=True)


def scenario(installed, tmp_path, monkeypatch, policy_inputs):
    root = tmp_path / "scenario"
    root.mkdir()
    case = build_case(installed, root, monkeypatch, policy_inputs)
    case = replace(case, env={**case.env, "C101_FIXTURE_PRINCIPAL": case.lease.session})
    install_extension(*installed)
    case.run("managed", "pickup", STORY, *case.scope).completed()
    adopt_managed_custody(case, installed[1])
    assert case.state().phase == "dev"
    case.update(recovery_operation=MERGE)
    phase("installed configured Dev custody")

    expansion_args = consumed_expansion(case)
    phase("canonical expansion reservation resolved")
    return review_checkpoint(case, tmp_path, expansion_args)


def review_checkpoint(case, tmp_path, expansion_args):
    git(case.root, "switch", "-q", BRANCH.removeprefix("refs/heads/"))
    final = configure_checker(case)
    execution = pre_push(case)
    pushed = push_source(case, final, "c101-push").completed()
    assert pushed["detail"]["source"] == final.model_dump(mode="json")
    tested = merge_candidate(case, case.base, final, "Original exact candidate")
    case.publish_ci(final, case.base, tested, "passed")
    case.run("promote", STORY, *case.scope).completed()
    write_review(case, case.state(), execution, final, REVIEW, "pass", None)
    approved = case.state()
    (activation,) = approved.facts("core.review.activated")
    assert approved.attempt.clock_mode == "review-stopped"
    passed_capsule = retained_capsule(case, approved, REVIEW)
    phase("exact independent Review and current hosted CI")

    prove_trip_control(case, tmp_path, expansion_args, approved)
    advanced, tested = ready_and_advance(case, approved, final)
    refreshed = case.managed("refresh-target").completed()["detail"]
    assert refreshed["status"] == "retained"
    assert refreshed["activation_event"] == activation["id"]
    assert (refreshed["previous_base"], refreshed["current_base"]) == (
        case.base.commit,
        advanced.commit,
    )
    publish_merge_candidate(case, final, advanced, tested)
    before = case.state()
    assert before.raw == approved.raw
    assert retained_capsule(case, before, REVIEW) == passed_capsule
    phase("ready, same-target C99 and fresh hosted CI")
    return case, expansion_args, advanced, final, tested, refreshed, passed_capsule


def consumed_expansion(case):
    installation, _ = _active_installation(Repository(case.root, PLANNING))
    repo = installation.repository
    anchor = case.root.parent / "trip-anchor.json"
    anchor.write_text(installation.store.model_dump_json())
    descriptor = state_directory(repo) / "installation.json"
    body = case.root.parent / "trip-draft.md"
    body.write_text("# Fixture scope\n\nRetain a real expansion intent.\n")

    def draft(title):
        detail = structured(
            case,
            "draft",
            "new",
            title,
            "--body-file",
            body,
            "--anchor",
            anchor,
            "--installation",
            descriptor,
        ).completed()
        return detail["entity"]["identity"]

    original = draft("Canonical C101 expansion")
    distinct = draft("Distinct C101 expansion")
    owner = OWNER.model_copy(
        update={
            "binding": case.lease.identity,
            "generation": case.lease.generation,
            "actor": OWNER.actor.model_copy(update={"session": case.lease.session}),
        }
    )
    service = expansion_graduation(installation, owner)
    target = DeliveryTarget(repository=installation.code_repository, ref=RELEASE)
    git(case.root, "fetch", "-q", CODE_REMOTE, f"{RELEASE}:{RELEASE}")
    intent = service.prepare_draft(original, uuid4().hex, target, kind="story")
    spec = ExpansionAuthority(
        origin=STORY,
        attempt=case.lease.attempt,
        generation=case.lease.generation,
        reservation=intent.operation_id,
        kind="story",
        draft_handle=original,
        reason="Reserve the first exact expansion",
        issuer_route="local",
    )
    intent = intent.model_copy(
        update={
            "finalization": FrozenFinalization.from_intent(
                FinalizationIntent(
                    kind=EXPANSION_FINALIZER,
                    version=1,
                    related_preconditions=(),
                    payload=spec.model_dump_json().encode(),
                )
            )
        }
    )
    reserved = reserve_expansion(service, STORY, intent).command
    assert (reserved.local, reserved.publication) == ("completed", "verified"), reserved
    assert case.state().attempt.clock_mode == "expansion-paused"
    resumed = resolve_expansion(service, STORY, intent.operation_id, child=None).command
    assert (resumed.local, resumed.publication) == ("completed", "verified"), resumed
    at = case.state()
    (fact,) = at.facts("core.expansion.reserved")
    assert fact["data"]["intent"] == intent.model_dump_json()
    assert at.attempt.clock_mode == "active"
    (resolution,) = at.facts("core.expansion.reservation-resolved")
    assert (resolution["data"]["reservation"], resolution["data"]["disposition"]) == (
        spec.reservation,
        "no-child",
    )
    return (
        "expand",
        STORY,
        "--kind",
        "story",
        "--draft",
        distinct,
        "--reason",
        "A second fixture expansion",
        *case.scope,
    )


def prove_trip_control(case, tmp_path, expansion_args, before):
    # The binding and remote anchors retain absolute paths. Run the destructive
    # positive fixture control with a distinct directory copy at the same path.
    work = case.root.parent
    pristine = tmp_path / "pre-trip-copy"
    copytree(work, pristine)
    try:
        result = structured(case, *expansion_args)
        assert (result.status, result.payload["local"], result.payload["issue"]) == (
            1,
            "refused",
            None,
        ), result
        assert "second-expansion" in result.payload["evidence"]
        stopped = case.state()
        policy = preflight_policy(
            _active_installation(Repository(case.root, PLANNING))[0]
        ).policy
        assert stopped.phase == load_profile(policy).recovery.trip != before.phase
        assert (
            stopped.attempt.closed and stopped.attempt.clock_mode == "terminal-closed"
        )
        (trip,) = stopped.facts("core.trip.recorded")
        assert trip["data"]["cause"] == "second-expansion"
        assert trip["data"]["proof_refs"] == [f"planning:{before.snapshot.revision}"]
        assert not stopped.facts("core.delivery.admitted")
    finally:
        work.rename(tmp_path / "observed-trip-control")
        pristine.rename(work)
    assert case.state() == before


def structured(case, *args):
    process = invoke(
        case.executable, "--json", *map(str, args), cwd=case.root, env=case.env
    )
    assert process.stdout, (args, process.stderr)
    return Response(process.returncode, loads(process.stdout))


def frontier(case):
    return (
        case.state(),
        git(case.root, "rev-parse", PLANNING),
        git(case.code, "for-each-ref", "--format=%(refname) %(objectname)"),
        case.broker(),
    )


def hosted_intent(case, python):
    script = """
from aitm_core.cli.managed_lifecycle import _installed_runtime
runtime = _installed_runtime().runtime
basis = runtime.current_pr(runtime.lease().session, None)
assert basis.delivery_intent is not None
print(basis.delivery_intent.content.decode("utf-8"))
"""
    result = invoke(python, "-I", "-c", script, cwd=case.root, env=case.env)
    assert result.returncode == 0, result.stderr
    raw = result.stdout.removesuffix("\n").encode()
    intent = DeliveryIntent.model_validate_json(raw)
    assert intent.content == raw
    return intent


def refuse_legacy(case, intent):
    path = case.root.parent / "legacy-delivery.json"
    path.write_bytes(intent.content)
    before = frontier(case)
    denied = case.run(
        "deliver", "--story", STORY, "--managed-intent", path, *case.scope
    )
    assert (denied.status, denied.payload["local"]) == (5, "unavailable"), denied
    assert denied.payload["operation_id"] == intent.operation
    assert denied.payload["evidence"] == [
        "Hosted target effects require a registered hosted adapter."
    ]
    assert frontier(case) == before
    assert not before[0].facts("core.delivery.admitted")


def admit_and_lose(case, advanced, final, tested, intent):
    host = Host(case.state_file.with_name("c100-broker.json"), case.code)
    host.arm_merge_ack_loss(MERGE)
    response = case.managed(
        "merge",
        "--operation-id",
        MERGE,
        "--method",
        "merge",
        "--head",
        tested.commit,
        "--tree",
        tested.tree,
    )
    assert_held(response)
    pending = case.state()
    assert pending.phase == "review" and not pending.attempt.closed
    (event,) = pending.facts("core.delivery.admitted")
    assert not pending.facts("core.delivery.verified")
    fact = DeliveryAdmitted.model_validate_json(dumps(event["data"]))
    raw = git(
        case.planning, "show", f"{pending.snapshot.revision}:{fact.path}"
    ).encode()
    claim = DeliveryClaim.model_validate_json(raw)
    assert (
        claim.content == raw and claim.digest == fact.claim and claim.intent == intent
    )
    assert claim.hosted is not None
    held_dispatch = claim.hosted.dispatch
    assert case.broker()["merge_fault"] == {
        "operation": MERGE,
        "dispatch": held_dispatch,
        "hold": True,
        "calls": 1,
    }
    ordered = [
        item
        for item in case.broker()["ordered"].values()
        if item["send"]["request"]["route"] == "merge"
    ]
    (sent,) = ordered
    assert sent["send"]["dispatch"] == held_dispatch
    assert sent["send"]["delivery_claim"] == claim.digest
    marker = claim.hosted.read
    raw = git(
        case.planning, "show", f"{pending.snapshot.revision}:{marker.path}"
    ).encode()
    assert sha256(raw).hexdigest() == marker.digest
    original = IncarnationRecord.model_validate_json(raw).governed.slot
    assert original.claim.state == "sent" and original.claim.dispatch == held_dispatch
    assert original.intent.request.claim == claim.intent.digest
    assert snapshot(case.code, RELEASE) == tested
    assert git(case.code, "show", "-s", "--format=%P", tested.commit).split() == [
        advanced.commit,
        final.commit,
    ]
    return host, claim, pending


def assert_held(response):
    payload = response.payload
    detail, result = payload["detail"], payload["result"]
    assert (response.status, result["local"], result["publication"]) == (
        5,
        "unavailable",
        "pending",
    ), response
    assert (
        result["recovery"] == result["operation_id"] == detail["operation_id"] == MERGE
    )
    assert detail["status"] == "pending"


def cli_reconcile(case, arguments):
    return case.run(
        "managed",
        "pr-reconcile",
        arguments["story"],
        "--binding",
        arguments["binding"],
        "--generation",
        arguments["generation"],
        "--session",
        arguments["session"],
        "--pull-request",
        arguments["pull_request"],
        "--incarnation",
        arguments["incarnation"],
        "--operation-id",
        arguments["operation_id"],
    )


def begin_mcp(client):
    response = client.request(
        "initialize",
        {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "c101-witness", "version": "1"},
        },
    )["result"]
    assert response["protocolVersion"] == PROTOCOL_VERSION
    assert response["capabilities"] == {"tools": {}}
    assert response["serverInfo"]["name"] == "aitm-c101-fixture"
    client.notify("notifications/initialized")
    (listed,) = client.request("tools/list")["result"]["tools"]
    route = MANAGED_OPERATIONS[RECOVER].describe()
    assert {
        "name": listed["name"],
        "input": listed["inputSchema"],
        "output": listed["outputSchema"],
    } == {"name": TOOL_NAME, "input": route.arguments, "output": route.result}
    return listed


def mcp_reconcile(client, arguments):
    frame = client.request("tools/call", {"name": TOOL_NAME, "arguments": arguments})
    result = frame["result"]
    payload = result["structuredContent"]
    (block,) = result["content"]
    assert block["type"] == "text" and loads(block["text"]) == payload
    parsed = MANAGED_OPERATIONS[RECOVER].result.model_validate_json(dumps(payload))
    assert result["isError"] == (parsed.exit_code != 0)
    return payload


def without_diagnostic_id(case, payload):
    assert payload["detail"] is None, payload
    command = payload["result"].copy()
    identity = command.pop("operation_id")
    assert fullmatch("[a-f0-9]{32}", identity) and command["recovery"] is None
    path = _record_path(identity)
    for repo in (case.root, case.planning):
        assert not git(repo, "ls-tree", "--name-only", PLANNING, "--", path)
    return {**payload, "result": command}


def transport_recovery(case, python, host, claim, tested):
    arguments = {
        "story": STORY,
        "binding": case.lease.identity,
        "generation": case.lease.generation,
        "session": case.lease.session,
        "pull_request": str(STORY),
        "incarnation": "c100-work-incarnation",
        "operation_id": MERGE,
        "version": 1,
    }
    before = frontier(case)
    cli_catalog = case.run("managed", "catalog", "--operation-id", RECOVER).completed()
    (catalog,) = cli_catalog["detail"]["operations"]
    with open_mcp(python, case.root, case.env, timeout=60) as client:
        tool = begin_mcp(client)
        assert tool["inputSchema"] == catalog["arguments"]
        assert tool["outputSchema"] == catalog["result"]
        assert frontier(case) == before
        bad_tool = client.request(
            "tools/call", {"name": "no_such_tool", "arguments": arguments}
        )
        assert bad_tool["error"]["code"] == -32602 and "result" not in bad_tool
        cli = cli_reconcile(case, arguments)
        assert_held(cli)
        assert cli.payload["detail"]["dispatch"] == claim.hosted.dispatch
        assert cli.payload == mcp_reconcile(client, arguments)
        scope_reason = "The managed pull request differs from its authenticated scope."
        for change, reason in (
            (
                {"story": STORY + 1},
                "The managed operation differs from its authenticated scope or capability.",
            ),
            (
                {"generation": case.lease.generation + 1},
                "The managed PR differs from the authenticated binding.",
            ),
            ({"pull_request": str(STORY + 1)}, scope_reason),
            ({"incarnation": "foreign-incarnation"}, scope_reason),
            (
                {"operation_id": "foreign-operation"},
                "The requested operation differs from the retained managed identity.",
            ),
        ):
            foreign = {**arguments, **change}
            denied = cli_reconcile(case, foreign)
            assert denied.status == 1
            assert denied.payload["result"]["evidence"] == [reason]
            assert without_diagnostic_id(case, denied.payload) == without_diagnostic_id(
                case, mcp_reconcile(client, foreign)
            )
    foreign_case = replace(
        case,
        env={**case.env, "C101_FIXTURE_PRINCIPAL": "unauthorized-fixture-actor"},
    )
    with open_mcp(python, case.root, foreign_case.env, timeout=60) as client:
        begin_mcp(client)
        denied = cli_reconcile(foreign_case, arguments)
        assert denied.status == 5
        assert denied.payload["result"]["evidence"] == [
            "The managed lifecycle capability is unavailable for this scope."
        ]
        assert without_diagnostic_id(case, denied.payload) == without_diagnostic_id(
            case, mcp_reconcile(client, arguments)
        )
    assert frontier(case) == before
    phase("pending CLI/MCP equality, refusals and unchanged durable frontier")

    host.release_merge_readback(claim.hosted.dispatch)
    recovered = cli_reconcile(case, arguments).completed()
    assert recovered["result"]["publication"] == "verified"
    assert (
        recovered["result"]["operation_id"]
        == recovered["detail"]["operation_id"]
        == MERGE
    )
    assert recovered["detail"]["result"] == tested.model_dump(mode="json")
    settled = frontier(case)
    assert settled[3]["ordered"] == before[3]["ordered"]
    assert settled[3]["merge_fault"]["calls"] == 1
    with open_mcp(python, case.root, case.env, timeout=60) as client:
        begin_mcp(client)
        assert mcp_reconcile(client, arguments) == recovered
    assert cli_reconcile(case, arguments).completed() == recovered
    assert frontier(case) == settled
    phase("settled CLI/MCP exact replay and one host send")
    return recovered, settled[0]


def installed_pivot(case):
    child_env = case.env.copy()
    for name in ("CODEX_THREAD_ID", "CLAUDECODE", "GROK_SESSION_ID"):
        child_env.pop(name, None)
    master, slave = openpty()
    try:
        with Popen(
            [
                case.executable,
                "--json",
                "pivot",
                str(STORY),
                "--reason",
                PIVOT_REASON,
                "--scope-change",
                PIVOT_SCOPE,
            ],
            cwd=case.root,
            env=child_env,
            stdin=slave,
            stdout=slave,
            stderr=PIPE,
        ) as process:
            try:
                _, stderr = process.communicate(timeout=60)
            except TimeoutExpired:
                process.kill()
                process.communicate()
                raise
            set_blocking(master, False)
            assert not stderr, stderr
            return Response(process.returncode, loads(read(master, 8192)))
    finally:
        close(slave)
        close(master)


def verify_pivot_fence(case, landed):
    installation, _ = _active_installation(Repository(case.root, PLANNING))
    prepared = preflight_policy(installation)
    assert prepared.views.planning.observed_commit == landed.snapshot.revision
    policy = prepared.policy
    assert policy is not None
    repo = installation.repository
    graph = read_graph(repo, landed.snapshot)
    operation = pivot(
        HumanContext(interactive=True, known_agent=False),
        graph,
        load_profile(policy),
        policy.config.enforcement.mode,
        OperationOwner(actor=EventActor(kind="human", harness="aitm-cli")),
        policy.source.digest,
        STORY,
        PIVOT_REASON,
        PIVOT_SCOPE,
        repository=repo,
        snapshot=landed.snapshot,
    )
    decision = admit_after_delivery_observation(graph.states, operation)
    assert (decision.outcome, decision.reason) == (PreflightOutcome.BLOCKED, FENCED)
    return prepared.evidence


def check_fences(case, expansion_args):
    before = frontier(case)
    expanded = structured(case, *expansion_args)
    assert (expanded.status, expanded.payload["issue"]) == (1, None), expanded
    assert FENCED in expanded.payload["evidence"]
    assert frontier(case) == before
    refused_pivot = installed_pivot(case)
    assert (refused_pivot.status, refused_pivot.payload["local"]) == (1, "refused"), (
        refused_pivot
    )
    staged_evidence = verify_pivot_fence(case, before[0])
    assert tuple(refused_pivot.payload["evidence"]) == staged_evidence, refused_pivot
    assert frontier(case) == before
    abandoned = case.run(
        "abandon", STORY, "--reason", "Fixture abandonment control", *case.scope
    )
    assert (abandoned.status, abandoned.payload["local"]) == (1, "refused"), abandoned
    assert abandoned.payload["evidence"] == [
        "Verified delivery requires the dedicated closeout route."
    ]
    assert frontier(case) == before
    phase(
        f"verified trip, cooperative pivot ({refused_pivot.payload['evidence']}) and direct abandon fences"
    )


def verify_delivery(
    case, recovered, landed, claim, tested, advanced, final, refreshed, capsule
):
    assert landed.phase == "review" and not landed.attempt.closed
    (row,) = landed.facts("core.delivery.verified")
    fact = DeliveryVerified.model_validate_json(dumps(row["data"]))
    proof = read_delivery_proof(
        git(
            case.planning, "show", f"{landed.snapshot.revision}:{fact.proof_refs[0]}"
        ).encode(),
        fact,
    )
    assert proof is not None and proof.result == tested
    assert proof.ordered_parents == (advanced.commit, final.commit)
    assert proof.application == claim.intent.application
    assert proof.review == claim.intent.review
    assert proof.review.activation_event == refreshed["activation_event"]
    assert proof.application.ci.candidate.tested == tested
    assert recovered["detail"]["proof_refs"] == list(proof.proof_refs)
    assert f"delivery-claim:{claim.digest}" in proof.proof_refs
    assert f"host-effect:{claim.hosted.dispatch}:{claim.digest}" in proof.proof_refs
    assert retained_capsule(case, landed, REVIEW) == capsule
    reconciled = case.run("evidence", "reconcile", STORY, *case.scope).completed()
    assert f"Exact retained delivery {proof.digest}." in reconciled["evidence"]
    assert case.state() == landed
    return proof, row


def interrupted_closeout(case, tmp_path, landed, proof, delivery):
    before = frontier(case)
    assert before[0] == landed
    retro = Path(JOURNAL).parent / "retro" / "c101.md"
    authored = f"# C101 retrospective\n\nVerified delivery {proof.digest}.\n"
    (case.root / retro).parent.mkdir(parents=True, exist_ok=True)
    (case.root / retro).write_text(authored)
    fault = planning_ack_fault(tmp_path, case.root, case.planning, PLANNING, case.env)
    args = (
        "signoff",
        "--story",
        STORY,
        "--retro",
        retro,
        "--confidence",
        4,
        *case.scope,
    )
    original = run(case.root, case.executable, fault.env, *args)
    assert (
        original.status,
        original.payload["local"],
        original.payload["publication"],
    ) == (
        4,
        "completed",
        "pending",
    ), original
    operation = original.payload["operation_id"]
    done = case.state()
    assert done.phase == "done" and done.attempt.clock_mode == "terminal-closed"
    assert done.attempt.started == landed.attempt.started
    assert done.facts("core.delivery.verified") == [delivery]
    assert (
        git(
            case.planning,
            "rev-list",
            "--count",
            f"{landed.snapshot.revision}..{done.snapshot.revision}",
        )
        == "1"
    )
    (terminal,) = done.facts("core.attempt.closed")
    (signed,) = done.facts("core.signoff.recorded")
    assert terminal["operation_id"] == signed["operation_id"] == operation
    path = Path(JOURNAL).parent / "evidence" / "closeout" / f"{operation}.json"
    repo = Repository(case.root, PLANNING)
    paths = (str(path), str(retro))
    written = repo.read_blobs(done.snapshot.tree, paths)
    receipt = written[str(path)]
    assert written[str(retro)] == authored.encode()
    close_receipt = CloseReceipt.model_validate_json(receipt)
    assert close_receipt.disposition == "delivered"
    assert close_receipt.delivery_digest == proof.digest
    assert close_receipt.retro_digest == sha256(authored.encode()).hexdigest()
    assert f"delivery:{delivery['id']}" in close_receipt.proof_refs
    assert [event for event in fault.events() if event["kind"] == "receive-pack"] == [
        {
            "kind": "receive-pack",
            "before": landed.snapshot.revision,
            "after": done.snapshot.revision,
            "status": 0,
            "dropped": True,
        },
    ]
    assert any(event["kind"] == "masked-advertisement" for event in fault.events())

    fault.disarm()
    replayed = run(case.root, case.executable, fault.env, *args).completed()
    assert (
        replayed["operation_id"] == operation and replayed["publication"] == "verified"
    )
    assert "Retained exact sign-off for delivered." in replayed["evidence"]
    assert case.state() == done
    assert repo.read_blobs(done.snapshot.tree, paths) == written
    assert (
        len([event for event in fault.events() if event["kind"] == "receive-pack"]) == 1
    )
    assert any(
        event["kind"] == "advertisement" and done.snapshot.revision in event["result"]
        for event in fault.events()
    )
    assert frontier(case)[2:] == before[2:]
    phase("one real interrupted planning receive and cold exact Done replay")


def recover_checkpoint(tmp_path, python, prepared):
    case, expansion_args, advanced, final, tested, refreshed, capsule = prepared
    intent = hosted_intent(case, python)
    assert intent.result == tested and intent.previous_target == advanced.commit
    refuse_legacy(case, intent)
    host, claim, pending = admit_and_lose(case, advanced, final, tested, intent)
    before = frontier(case)
    trip = structured(case, *expansion_args)
    assert (
        trip.status == 1
        and "delivery-observation-unresolved" in trip.payload["evidence"]
    )
    assert frontier(case) == before and before[0] == pending
    phase("legacy delivery held and one hosted merge acknowledgement lost")

    recovered, landed = transport_recovery(case, python, host, claim, tested)
    proof, row = verify_delivery(
        case, recovered, landed, claim, tested, advanced, final, refreshed, capsule
    )
    check_fences(case, expansion_args)
    interrupted_closeout(case, tmp_path, landed, proof, row)


def test_installed_cli_and_mcp_replay_exact_hosted_delivery_and_closeout(
    installed, tmp_path, monkeypatch, policy_inputs
):
    prepared = scenario(installed, tmp_path, monkeypatch, policy_inputs)
    recover_checkpoint(tmp_path, installed[1] / "python", prepared)
