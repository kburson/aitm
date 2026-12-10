"""Exercise C95 selector policy against exact typed input and the C13 registry."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core import services
from aitm_core.cli import test as test_cli
from aitm_core.config import CommittedFile
from aitm_core.execution import admission
from aitm_core.ext import discovery
from aitm_core.ext.api import TestSelectorRegistration as SelectorRegistration
from aitm_core.ext.registry import RegistrationError, load_extensions
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import ExtensionConfig
from aitm_core.models.config import TestConfig as VerificationConfig
from aitm_core.models.config import TestSelection as SelectionPolicy
from aitm_core.models.selection import SelectionRequest, SelectorProof
from aitm_core.models.verification import CapturedInput, CapturedInputs, CaptureManifest
from aitm_core.rules.trips import current_attempt
from aitm_core.verification import receipts, run
from aitm_core.verification.lanes import CapturedExport, ContainmentCapability
from aitm_core.verification.provision import (
    EnvironmentIdentity,
    EnvironmentReceipt,
    EnvironmentResult,
    PreparedEnvironment,
    ProvisionTools,
)
from aitm_core.verification.receipts import VerificationReceipt, qualified_capture_bytes
from aitm_core.verification.selection import resolve_test_selection
from tests.unit.test_c13 import extension, slot
from tests.unit.test_c32 import execution_boundary as execution_boundary

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
BASE = SourceSnapshot(commit="c" * 40, tree="d" * 40)
POLICY = SourceSnapshot(commit="e" * 40, tree="f" * 40)
CONTENT = CommittedFile(".aitm.toml", b"exact fixture policy")
TEST_FILE = "tests/test_core.py"


def fixture(*, on_unavailable="baseline", enabled=("fixture",), selection=True):
    test = VerificationConfig(
        command="uv run pytest",
        inputs=(),
        assurance="captured-export",
        prepare_network="deny",
        selection=SelectionPolicy(strategy="fixture", on_unavailable=on_unavailable)
        if selection
        else None,
    )
    policy = SimpleNamespace(
        revision=POLICY.commit,
        tree=POLICY.tree,
        source=CONTENT,
        config=SimpleNamespace(
            test=test,
            extensions=ExtensionConfig(enabled=enabled),
            providers=SimpleNamespace(githost="github"),
        ),
    )
    manifest = CaptureManifest(
        authority_store="planning",
        story=42,
        attempt="attempt",
        binding="binding",
        generation=1,
        branch="refs/heads/test",
        source=SOURCE,
        policy=POLICY,
        policy_digest=CONTENT.digest,
        declarations=(),
        output_roots=(),
        entries=(
            CapturedInput(
                path=TEST_FILE, origin="tracked", digest="a" * 64, executable=False
            ),
        ),
    )
    return policy, SelectionRequest(base=BASE, manifest=manifest)


def provider(choose, **values):
    return extension(
        "fixture",
        test_selector=SelectorRegistration(
            id="fixture.select", version=1, select=choose
        ),
        **values,
    )


def resolve(policy, request, *declarations):
    return resolve_test_selection(
        request, policy, load_extensions(policy, declarations)
    )


def test_resolved_obligations_remain_bound_and_are_literal_arguments():
    policy, request = fixture()
    obligation = TEST_FILE + "::test_case[with spaces]"
    selector = provider(
        lambda selected: SelectorProof(
            request=selected.digest,
            outcome="selected",
            obligations=(obligation,),
            reason="covered",
        )
    )
    result = resolve(policy, request, selector)
    assert result.mode == "selected"
    assert (
        result.command
        == "uv run pytest -- 'tests/test_core.py::test_case[with spaces]'"
    )
    assert result.obligations == (obligation,)
    assert (result.provider, result.provider_version) == ("fixture.select", "0.1.0")
    assert result.capture_manifest == request.manifest.digest
    assert result.policy_digest == sha256(CONTENT.content).hexdigest()
    assert result.request_digest == request.digest
    assert request.model_copy(update={"base": SOURCE}).digest != request.digest


@pytest.mark.parametrize("source", ["missing", "disabled", "incompatible", "explicit"])
@pytest.mark.parametrize("rule,expected", [("baseline", "baseline"), ("hold", "hold")])
def test_unavailability_obeys_the_committed_policy(source, rule, expected):
    policy, request = fixture(
        on_unavailable=rule, enabled=() if source == "disabled" else ("fixture",)
    )
    declared = (
        ()
        if source == "missing"
        else (
            provider(
                lambda query: SelectorProof(
                    request=query.digest, outcome="unavailable", reason="no map"
                ),
                requires_core=">=999" if source == "incompatible" else ">=0.1,<0.2",
            ),
        )
    )
    result = resolve(policy, request, *declared)
    assert result.mode == expected
    assert result.command == ("uv run pytest" if expected == "baseline" else None)
    assert result.fallback == (expected == "baseline")
    assert result.reason


@pytest.mark.parametrize("outcome", ["selected", "unavailable", "baseline", "failed"])
def test_stale_proof_never_enables_fallback(outcome):
    policy, request = fixture()
    result = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request="0" * 64, outcome=outcome, reason="another capture"
            ),
        ),
    )
    assert result.mode == "failed" and not result.fallback
    assert result.command is None


@pytest.mark.parametrize(
    "obligations", [(), ("../outside.py",), (TEST_FILE, TEST_FILE), (TEST_FILE + "::",)]
)
def test_invalid_obligations_never_enlarge_the_admitted_test_command(obligations):
    policy, request = fixture()
    result = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest,
                outcome="selected",
                obligations=obligations,
                reason="invalid",
            ),
        ),
    )
    assert result.mode == "failed" and result.command is None


def test_selector_failure_is_not_unavailability():
    policy, request = fixture()

    def broken(_query):
        raise RuntimeError("bad provider")

    result = resolve(policy, request, provider(broken))
    assert result.mode == "failed" and result.command is None and not result.fallback


def test_unconfigured_selection_keeps_the_authored_baseline():
    policy, request = fixture(selection=False)
    result = resolve(policy, request)
    assert result.mode == "baseline" and not result.fallback
    assert result.command == "uv run pytest"


def test_selector_namespace_cannot_collide_with_a_workflow_slot():
    policy, _ = fixture()
    selector = provider(lambda query: None, capabilities=(slot("fixture.select"),))
    with pytest.raises(RegistrationError, match="duplicate registration"):
        load_extensions(policy, (selector,))


def test_reused_registry_cannot_override_current_committed_disable():
    policy, request = fixture(enabled=())
    former, _ = fixture()
    selector = provider(
        lambda query: SelectorProof(
            request=query.digest,
            outcome="selected",
            obligations=(TEST_FILE,),
            reason="previously enabled",
        )
    )
    decision = resolve_test_selection(
        request, policy, load_extensions(former, (selector,))
    )
    assert decision.mode == "baseline" and decision.fallback
    assert decision.obligations == ()


def test_invalid_typed_provider_result_cannot_be_used_as_unavailability():
    policy, request = fixture()
    selector = provider(
        lambda query: SelectorProof.model_construct(
            request=query.digest, outcome="unavailable", reason=""
        )
    )
    decision = resolve(policy, request, selector)
    assert decision.mode == "failed" and not decision.fallback


def test_exact_explicit_selector_failure_does_not_fallback():
    policy, request = fixture()
    decision = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest, outcome="failed", reason="incomplete map"
            )
        ),
    )
    assert decision.mode == "failed" and not decision.fallback
    assert decision.reason == "incomplete map"


def test_full_suite_proof_is_not_unavailability_under_hold_policy():
    policy, request = fixture(on_unavailable="hold")
    decision = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest, outcome="baseline", reason="shared input"
            )
        ),
    )
    assert decision.mode == "baseline" and not decision.fallback
    assert decision.command == "uv run pytest" and decision.reason == "shared input"


class FixtureContainedLane:
    """Containment capability and command wrapper supplied by the test boundary."""

    def probe(self):
        return ContainmentCapability("contained", "Fixture containment is ready.")

    def command(self, resources):
        exported = CapturedExport().command(resources)
        return replace(exported, argv=("/fixture/containment", *exported.argv))


@pytest.fixture(params=["captured-export", "contained"])
def managed_selection(request, execution_boundary, monkeypatch, tmp_path):
    service, coords = execution_boundary
    assurance = request.param
    anchor = service.installation
    repo = anchor.repository
    base = coords.candidate.source
    assert base != SOURCE
    repo.code_trees[SOURCE.commit] = SOURCE.tree
    repo.refs.refs[repo.branch] = SOURCE.commit
    policy, _ = fixture()
    policy.config.test = policy.config.test.model_copy(
        update={"command": "uv run python verify.py", "assurance": assurance}
    )
    selected = "test_selected.py"
    failure = "test_failure.py"
    captured_files = {
        "verify.py": b"# verification entry point\n",
        selected: b'print("selected runner")\n',
        failure: b'print("selected failure")\nraise SystemExit(7)\n',
    }
    entries = tuple(
        CapturedInput(
            path=path,
            origin="tracked",
            digest=sha256(raw).hexdigest(),
            executable=False,
        )
        for path, raw in sorted(captured_files.items())
    )
    tools = ProvisionTools(
        installer="/fixture/bin/uv",
        installer_version="uv fixture",
        installer_digest="a" * 64,
        python="/fixture/bin/python",
        python_version="Python fixture",
        python_digest="b" * 64,
        platform="fixture",
    )
    launches = []
    provisions = []
    captures = []
    capture_paths = []

    def preflight(installation, *, ports):
        observed = repo.preflight(installation, ports=ports)
        observed.policy = policy
        return observed

    def capture_inputs(installation, binding, committed):
        assert installation is anchor and committed is policy and binding.source == base
        directory = tmp_path / f"capture-{len(capture_paths)}"
        manifest = CaptureManifest(
            authority_store=anchor.store.store_uuid,
            story=coords.story,
            attempt=coords.attempt,
            binding=coords.binding,
            generation=coords.generation,
            branch=repo.branch,
            source=SOURCE,
            policy=SourceSnapshot(commit=committed.revision, tree=committed.tree),
            policy_digest=committed.source.digest,
            declarations=(),
            output_roots=(),
            entries=entries,
        )
        inputs = CapturedInputs(directory, manifest)
        inputs.source_directory.mkdir(parents=True)
        for path, content in captured_files.items():
            (inputs.source_directory / path).write_bytes(content)
        captures.append(manifest)
        capture_paths.append(inputs.source_directory)
        return inputs

    def provision(installation, binding, committed, capture, *, offline):
        assert offline and installation is anchor and committed is policy
        assert binding.source == base and capture.manifest == captures[-1]
        made = PreparedEnvironment(
            tmp_path / "runtime",
            EnvironmentReceipt(
                identity=EnvironmentIdentity(
                    capture=capture.manifest.digest,
                    source=capture.manifest.source,
                    project_digest="c" * 64,
                    lock_digest="d" * 64,
                    policy=capture.manifest.policy,
                    policy_digest=committed.source.digest,
                    tools=tools,
                ),
                runtime="environment-fixture00",
                inventory_digest="e" * 64,
            ),
        )
        provisions.append(made)
        return EnvironmentResult("ready", made)

    def validate(installation, binding, committed, inputs, runtime):
        assert installation is anchor and binding.source == base and committed is policy
        assert runtime is provisions[-1]
        assert inputs.manifest.digest == runtime.receipt.identity.capture
        return EnvironmentResult("ready", runtime)

    prefix = ("/fixture/containment",) if assurance == "contained" else ()
    baseline_argv = (
        *prefix,
        tools.installer,
        "--no-config",
        "run",
        "--no-sync",
        "--offline",
        "--no-python-downloads",
        "--",
        "python",
        "verify.py",
    )
    allowed = {
        (*baseline_argv, "--", selected): (b"selected runner\n", 0),
        baseline_argv: (b"baseline runner\n", 0),
        (*baseline_argv, "--", failure): (b"selected failure\n", 7),
    }

    def launch(process, stdout, stderr):
        from aitm_core.verification.process import ProcessResult

        assert process.argv in allowed and process.cwd == capture_paths[-1]
        assert process.environment["UV_PROJECT_ENVIRONMENT"] == str(
            provisions[-1].directory
        )
        output, status = allowed[process.argv]
        stdout.write_bytes(output)
        stderr.write_bytes(b"")
        launches.append((process.argv, status))
        return lambda: ProcessResult(status)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(test_cli, "Repository", lambda *_: repo)
    monkeypatch.setattr(
        test_cli, "_active_installation", lambda selected: (anchor, None)
    )
    monkeypatch.setattr(run, "preflight_policy", preflight)
    monkeypatch.setattr(admission, "preflight_policy", preflight)
    monkeypatch.setattr(
        services,
        "bound_attempt_check",
        lambda context, _: service.ports.attempt_preflight(context),
    )
    monkeypatch.setattr(discovery, "installed_declarations", lambda: ())
    monkeypatch.setattr(run, "capture_inputs", capture_inputs)
    monkeypatch.setattr(run, "provision", provision)
    monkeypatch.setattr(run, "validate_environment", validate)
    monkeypatch.setattr(
        run, "NativeVerificationProcess", lambda: SimpleNamespace(start=launch)
    )
    if assurance == "contained":

        def contained_lane(selected_assurance):
            assert selected_assurance == "contained"
            return FixtureContainedLane()

        monkeypatch.setattr(run, "select_lane", contained_lane)

    def installed():
        return test_cli.handle(
            ("test",),
            (
                str(coords.story),
                "--binding",
                coords.binding,
                "--generation",
                str(coords.generation),
                "--session",
                coords.session,
            ),
            ports=services.ServicePorts(),
        )

    def selected_run(choose):
        return run.run_verification(
            anchor,
            coords.story,
            coords.binding,
            coords.generation,
            coords.session,
            ports=replace(service.ports, extension_declarations=(provider(choose),)),
        )

    def hold():
        policy.config.test = policy.config.test.model_copy(
            update={
                "selection": SelectionPolicy(strategy="fixture", on_unavailable="hold")
            }
        )
        policy.source = CommittedFile(".aitm.toml", b"exact fixture hold policy")
        policy.revision = "1" * 40

    return SimpleNamespace(
        repo=repo,
        base=base,
        coords=coords,
        assurance=assurance,
        policy=policy,
        installed=installed,
        selected_run=selected_run,
        hold=hold,
        launches=launches,
        provisions=provisions,
        captures=captures,
        capture_paths=capture_paths,
        selected=selected,
        failure=failure,
        baseline_argv=baseline_argv,
    )


def persisted_run(boundary, result):
    path = Path(loads(result.evidence[0])["receipt"])
    receipt = VerificationReceipt.model_validate_json(path.read_bytes())
    content = path.with_name("manifest.json").read_bytes()
    output = path.with_name("stdout.log").read_bytes()
    stderr = path.with_name("stderr.log").read_bytes()
    repo = boundary.repo
    graph = repo.graph(repo, repo.tip())
    execution = current_attempt(graph.states[boundary.coords.story]).executions[
        receipt.request.execution_id
    ][-1]
    assert receipt.proof == execution.proof and execution.phase == "finished"
    assert receipt.stdout_sha256 == sha256(output).hexdigest()
    assert receipt.stderr_sha256 == sha256(stderr).hexdigest()
    assert receipt.capture_manifest == sha256(content).hexdigest()
    assert receipt.selected_assurance == receipt.proven_assurance == boundary.assurance
    assert (receipt.environment_identity, receipt.environment_inventory) == (
        boundary.provisions[-1].receipt.identity.digest,
        boundary.provisions[-1].receipt.inventory_digest,
    )
    if receipt.result == "passed":
        assert (
            qualified_capture_bytes(
                receipt,
                content,
                execution,
                story=boundary.coords.story,
                policy=boundary.policy.source.digest,
            )
            == content
        )
    return receipt, output


def test_managed_selection_retains_exact_receipts_and_never_launders_failure(
    managed_selection,
    monkeypatch,
):
    b = managed_selection
    seen = []
    filesystem = Mock(wraps=run.RUN_FILESYSTEM)
    monkeypatch.setattr(run, "RUN_FILESYSTEM", filesystem)
    monkeypatch.setattr(receipts, "RUN_FILESYSTEM", filesystem)

    def choose(path):
        def selected(request):
            seen.append(request)
            return SelectorProof(
                request=request.digest,
                outcome="selected",
                obligations=(path,),
                reason="captured fixture obligation",
            )

        return selected

    outcome = b.selected_run(choose(b.selected))
    assert outcome.local == LocalOutcome.COMPLETED, outcome
    selected, output = persisted_run(b, outcome)
    receipt_path = Path(loads(outcome.evidence[0])["receipt"])
    assert filesystem.mock_calls == [
        call.ensure_runs(receipt_path.parent.parent),
        call.create_run(receipt_path.parent),
        call.retain_manifest(
            receipt_path.with_name("manifest.json"), seen[0].manifest.content
        ),
    ]
    assert output == b"selected runner\n" and selected.source == SOURCE
    assert selected.command == (*b.baseline_argv, "--", b.selected)
    assert selected.selection.mode == "selected" and not selected.selection.fallback
    assert (
        selected.selection.capture_manifest
        == selected.capture_manifest
        == seen[0].manifest.digest
    )
    assert (
        selected.selection.policy_digest
        == selected.policy_digest
        == b.policy.source.digest
    )
    assert selected.selection.request_digest == seen[0].digest
    assert selected.selection.base == seen[0].base == b.base
    assert selected.selection.provider == "fixture.select"
    assert selected.selection.obligations == (b.selected,)
    legacy = selected.model_dump(mode="json", by_alias=True)
    legacy.pop("selection")
    assert VerificationReceipt.model_validate_json(dumps(legacy)).selection is None

    outcome = b.installed()
    assert outcome.local == LocalOutcome.COMPLETED, outcome
    baseline, output = persisted_run(b, outcome)
    assert output == b"baseline runner\n"
    assert baseline.command == b.baseline_argv
    assert baseline.selection.mode == "baseline" and baseline.selection.fallback
    assert "not installed" in baseline.selection.reason
    assert baseline.capture_manifest == selected.capture_manifest

    outcome = b.selected_run(choose(b.failure))
    assert outcome.local == LocalOutcome.REFUSED, outcome
    failed, output = persisted_run(b, outcome)
    assert output == b"selected failure\n"
    assert failed.result == "failed" and failed.exit_code == 7
    assert failed.selection.mode == "selected" and not failed.selection.fallback
    assert failed.command == (*b.baseline_argv, "--", b.failure)

    pinned = b.repo.tip()
    assert len(b.launches) == len(b.provisions) == 3
    assert b.launches == [
        (selected.command, 0),
        (baseline.command, 0),
        (failed.command, 7),
    ]
    stale = b.selected_run(
        lambda _: SelectorProof(
            request="0" * 64, outcome="unavailable", reason="stale proof"
        )
    )
    assert stale.local == LocalOutcome.REFUSED and not stale.pending
    decision = loads(stale.evidence[0])
    assert decision["mode"] == "failed" and not decision["fallback"]
    assert b.repo.tip() == pinned and len(b.launches) == len(b.provisions) == 3

    b.hold()
    held = b.installed()
    assert held.local == LocalOutcome.UNAVAILABLE and held.pending == (
        "test-selection",
    )
    decision = loads(held.evidence[0])
    assert decision["mode"] == "hold" and not decision["fallback"]
    assert (
        decision["policy_digest"]
        == b.captures[-1].policy_digest
        == b.policy.source.digest
    )
    assert b.captures[-1].digest != selected.capture_manifest
    assert b.repo.tip() == pinned and len(b.launches) == len(b.provisions) == 3

    histories = current_attempt(
        b.repo.graph(b.repo, pinned).states[b.coords.story]
    ).executions
    assert set(histories) == {
        item.request.execution_id for item in (selected, baseline, failed)
    }
    assert (
        sum(
            fact.phase == "started"
            for history in histories.values()
            for fact in history
        )
        == 3
    )
    assert len(b.capture_paths) == 5 and all(
        not path.parent.exists() for path in b.capture_paths
    )
