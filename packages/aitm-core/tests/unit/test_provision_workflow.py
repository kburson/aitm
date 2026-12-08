"""Decisions about reusing, staging, and publishing a verified environment."""

import json
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from subprocess import CalledProcessError
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from aitm_core.cli import test_prepare
from aitm_core.cli.app import build_cli
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.verification import CapturedInputs, CaptureManifest
from aitm_core.services import preflight_policy
from aitm_core.setup import init
from aitm_core.store.objects import GitCommandError
from aitm_core.verification import provision as unit
from tests.integration.test_c08 import PLANNING_REMOTE
from tests.support.c07 import PLANNING
from tests.support.c34 import seed_capture_authority

_SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
_TOOLS = unit.ProvisionTools(
    installer="/fixture/uv",
    installer_version="uv fixture",
    installer_digest="1" * 64,
    python="/fixture/python",
    python_version="3.13.9",
    python_digest="2" * 64,
    platform="isolated fixture",
)
_MANIFEST = CaptureManifest(
    authority_store="fixture-planning",
    story=639,
    attempt="fixture",
    binding="binding",
    generation=1,
    branch="refs/heads/fixture",
    source=_SOURCE,
    policy=_SOURCE,
    policy_digest="3" * 64,
    declarations=(),
    output_roots=(),
    entries=(),
)
_IDENTITY = unit.EnvironmentIdentity(
    capture=_MANIFEST.digest,
    source=_SOURCE,
    project_digest="4" * 64,
    lock_digest="5" * 64,
    policy=_SOURCE,
    policy_digest="3" * 64,
    tools=_TOOLS,
)
_CHANGED = _IDENTITY.model_copy(update={"capture": "8" * 64})
_RUNTIME_NAME = "environment-fixed_01"
_INVENTORY = "6" * 64
_INSTALLER_INVENTORY = "7" * 64


@pytest.fixture
def workflow(tmp_path, monkeypatch):
    inputs = CapturedInputs(tmp_path / "capture", _MANIFEST)
    repository, binding = object(), object()
    installation = SimpleNamespace(repository=repository)
    policy = SimpleNamespace(
        config=SimpleNamespace(test=SimpleNamespace(prepare_network="allow"))
    )
    state = SimpleNamespace(
        identity=_IDENTITY, cached=None, installer=False, guarded=False
    )
    state_root = tmp_path / "state"
    cache = state_root / "verification"
    marker = cache / "environments" / f"{_IDENTITY.digest}.json"
    prepared_directory = cache / "runtime" / _RUNTIME_NAME / "environment"
    staged = prepared_directory.parent
    installer_marker = cache / "installer" / ("9" * 64 + ".json")
    events = []
    directories = set()
    blobs = {}

    def identify(
        owner, checkout, resolved_policy, observed_inputs, *, filesystem, installer
    ):
        assert installer is selected_installer
        assert filesystem is selected_filesystem
        assert (owner, checkout, resolved_policy, observed_inputs) == (
            installation,
            binding,
            policy,
            inputs,
        )
        return state.identity

    def state_directory(actual_repository):
        assert actual_repository is repository
        return state_root

    @contextmanager
    def lock(path):
        assert path == marker
        state.guarded = True
        try:
            yield
        finally:
            state.guarded = False

    def read_back(actual_cache, identity, *, filesystem):
        assert state.guarded and (actual_cache, identity) == (cache, _IDENTITY)
        return state.cached

    def stage(directory):
        assert state.guarded and directory == cache / "runtime"
        directories.add(staged)
        return staged

    @contextmanager
    def scratch(directory):
        assert directory == staged
        temporary = staged / "scratch"
        directories.add(temporary)
        try:
            yield temporary
        finally:
            directories.difference_update(
                {path for path in directories if path.is_relative_to(temporary)}
            )
            for path in [path for path in blobs if path.is_relative_to(temporary)]:
                del blobs[path]

    def sync(installer, python, project, environment, temporary, *, offline):
        assert state.guarded
        assert (installer, python, project, environment) == (
            Path(_TOOLS.installer),
            Path(_TOOLS.python),
            inputs.source_directory,
            prepared_directory,
        )
        assert temporary.parent == staged and temporary in directories
        events.append(("sync", offline))
        directories.add(environment)
        blobs[environment / "installed"] = b"isolated fixture"
        if offline:
            assert blobs[temporary / "uv-cache" / "wheel"] == b"installer cache"
        if state.installer:
            directories.add(temporary / "uv-cache")
            blobs[temporary / "uv-cache" / "wheel"] = b"installer cache"

    def seal(path):
        assert path == prepared_directory and path / "installed" in blobs
        events.append(("seal", path))

    def inventory(path, python):
        assert (path, python) == (prepared_directory, _TOOLS.python)
        assert blobs[path / "installed"] == b"isolated fixture"
        events.append(("inventory", path))
        return _INVENTORY

    def relocate(path, destination):
        assert destination == staged / "installer-cache"
        assert blobs[path / "wheel"] == b"installer cache"
        directories.add(destination)
        blobs[destination / "wheel"] = blobs.pop(path / "wheel")

    def installer_inventory(path):
        assert path == staged / "installer-cache"
        assert blobs[path / "wheel"] == b"installer cache"
        return _INSTALLER_INVENTORY

    def publish(path, content):
        assert state.guarded and path in (marker, installer_marker)
        events.append(("publish", path, content))
        write_receipt(path, content)

    def write_receipt(path, content):
        assert path in (marker, installer_marker)
        blobs[path] = content

    def discard(path):
        assert path == staged
        events.append(("discard", path))
        directories.difference_update(
            {directory for directory in directories if directory.is_relative_to(path)}
        )
        for name in [name for name in blobs if name.is_relative_to(path)]:
            del blobs[name]

    identify_spy = Mock(side_effect=identify)
    cached_spy = Mock(side_effect=read_back)
    sync_spy = Mock(side_effect=sync)
    publish_spy = Mock(side_effect=publish)
    copy = Mock(side_effect=AssertionError("unexpected cached installer copy"))
    for name, value in {
        "_identify": identify_spy,
        "state_directory": state_directory,
        "_cached": cached_spy,
        "_installer_marker": Mock(return_value=installer_marker),
        "_copy_installer": copy,
    }.items():
        monkeypatch.setattr(unit, name, value)
    selected_installer = SimpleNamespace(prepare_locked=sync_spy)
    selected_filesystem = SimpleNamespace(
        lock=lock,
        stage_runtime=stage,
        scratch=scratch,
        is_directory=directories.__contains__,
        receipt_exists=blobs.__contains__,
        seal=seal,
        inventory=Mock(side_effect=inventory),
        relocate_installer=Mock(side_effect=relocate),
        installer_inventory=Mock(side_effect=installer_inventory),
        publish_receipt=publish_spy,
        discard=discard,
    )
    return SimpleNamespace(
        state=state,
        filesystem=selected_filesystem,
        blobs=blobs,
        directories=directories,
        staged=staged,
        marker=marker,
        installer_marker=installer_marker,
        prepared_directory=prepared_directory,
        policy=policy,
        events=events,
        inside_readback=read_back,
        write_receipt=write_receipt,
        publish=publish_spy,
        sync=sync_spy,
        cached=cached_spy,
        copy=copy,
        identify=identify_spy,
        inputs=inputs,
        installation=installation,
        binding=binding,
        provision=lambda **kwargs: unit.provision(
            installation,
            binding,
            policy,
            inputs,
            filesystem=selected_filesystem,
            installer=selected_installer,
            **kwargs,
        ),
        validate=lambda prepared: unit.validate_environment(
            installation,
            binding,
            policy,
            inputs,
            prepared,
            filesystem=selected_filesystem,
            installer=selected_installer,
        ),
    )


def _prepared(case):
    return unit.PreparedEnvironment(
        case.prepared_directory,
        unit.EnvironmentReceipt(
            identity=_IDENTITY, runtime=_RUNTIME_NAME, inventory_digest=_INVENTORY
        ),
    )


def test_provision_reuses_exact_cache_without_staging_or_sync(workflow):
    case = workflow
    cached = _prepared(case)
    case.state.cached = cached

    assert case.provision() == unit.EnvironmentResult("ready", cached)

    case.sync.assert_not_called()
    case.copy.assert_not_called()
    assert case.staged not in case.directories
    assert case.marker not in case.blobs


@pytest.mark.parametrize("changed", ("capture", "tool"))
def test_provision_refuses_cache_hit_if_identity_changes_during_readback(
    workflow, changed
):
    case = workflow
    case.state.cached = _prepared(case)

    def stale_read(*args, **kwargs):
        result = case.inside_readback(*args, **kwargs)
        case.state.identity = (
            _CHANGED
            if changed == "capture"
            else _IDENTITY.model_copy(
                update={
                    "tools": _TOOLS.model_copy(update={"installer_digest": "f" * 64})
                }
            )
        )
        return result

    case.cached.side_effect = stale_read

    result = case.provision()

    assert (
        result.status == "unavailable"
        and "changed during cache readback" in result.reason
    )
    case.sync.assert_not_called()
    assert case.marker not in case.blobs


@pytest.mark.parametrize("source", ["policy", "explicit"])
@pytest.mark.parametrize("artifact", ["absent", "corrupt", "verified"])
def test_offline_provision_requires_readable_exact_installer_cache(
    workflow, source, artifact
):
    case = workflow
    if source == "policy":
        case.policy.config.test.prepare_network = "deny"
    if artifact != "absent":
        case.blobs[case.installer_marker] = b"pinned installer marker"

        def copy_installer(_cache, _marker, destination, *, filesystem):
            if artifact == "corrupt":
                return False
            case.directories.add(destination)
            case.blobs[destination / "wheel"] = b"installer cache"
            return True

        case.copy.side_effect = copy_installer

    result = case.provision(offline=source == "explicit")

    if artifact == "verified":
        assert result == unit.EnvironmentResult("ready", _prepared(case))
        assert case.events[0] == ("sync", True)
        assert case.marker in case.blobs
        case.filesystem.relocate_installer.assert_not_called()
        case.filesystem.installer_inventory.assert_not_called()
        assert [entry.args[0] for entry in case.publish.call_args_list] == [case.marker]
        assert case.blobs[case.installer_marker] == b"pinned installer marker"
    else:
        assert result.status == "unavailable"
        expected = "unavailable offline" if artifact == "absent" else "failed readback"
        assert expected in result.reason
        case.sync.assert_not_called()
        assert case.staged not in case.directories and case.marker not in case.blobs
    if artifact == "absent":
        case.copy.assert_not_called()
    else:
        actual_cache, marker, destination = case.copy.call_args.args
        assert (actual_cache, marker) == (case.marker.parents[1], case.installer_marker)
        assert (
            destination.parent.parent == case.staged and destination.name == "uv-cache"
        )


@pytest.mark.parametrize("changed", ["before-sync", "after-inventory", "sync-failure"])
def test_provision_discards_unaccepted_stage_without_publishing(workflow, changed):
    case = workflow

    def before_sync(*_, **__):
        case.state.identity = _CHANGED
        return True

    def after_inventory(*_):
        case.state.identity = _CHANGED
        return _INVENTORY

    if changed == "before-sync":
        case.blobs[case.installer_marker] = b"installed"
        case.copy.side_effect = before_sync
    elif changed == "after-inventory":
        case.filesystem.inventory.side_effect = after_inventory
    else:

        def interrupted(
            _installer, _python, _project, environment, _scratch, *, offline
        ):
            assert not offline
            case.directories.add(environment)
            case.blobs[environment / "partial.txt"] = b"incomplete install"
            raise unit.ProvisionUnavailable("locked installer refused")

        case.sync.side_effect = interrupted

    result = case.provision(offline=changed == "before-sync")

    assert result.status == "unavailable"
    assert {
        "before-sync": "changed before installation",
        "after-inventory": "changed during provisioning",
        "sync-failure": "locked installer refused",
    }[changed] in result.reason
    if changed == "before-sync":
        case.sync.assert_not_called()
    assert case.events[-1] == ("discard", case.staged)
    case.publish.assert_not_called()
    assert case.staged not in case.directories and case.marker not in case.blobs
    assert case.prepared_directory / "partial.txt" not in case.blobs


@pytest.mark.parametrize(
    "cache_mode",
    ["absent", "accepted", "relocate-refused", "inventory-refused", "publish-refused"],
)
def test_online_provision_publishes_required_receipt_and_keeps_optional_cache_separate(
    workflow, cache_mode
):
    case = workflow
    case.state.installer = cache_mode != "absent"
    if cache_mode == "relocate-refused":
        case.filesystem.relocate_installer.side_effect = ValueError(
            "cache cannot be relocated"
        )
    elif cache_mode == "inventory-refused":
        case.filesystem.installer_inventory.side_effect = OSError(
            "cache cannot be verified"
        )
    elif cache_mode == "publish-refused":

        def publish(path, document):
            if path == case.installer_marker:
                raise OSError("optional installer marker unwritable")
            case.write_receipt(path, document)

        case.publish.side_effect = publish

    result = case.provision()

    assert result == unit.EnvironmentResult("ready", _prepared(case))
    assert (
        unit.EnvironmentReceipt.model_validate_json(case.blobs[case.marker])
        == result.prepared.receipt
    )
    assert json.loads(case.publish.call_args_list[0].args[1])["schema"] == (
        "aitm.prepared-environment/v1"
    )
    assert case.blobs[case.prepared_directory / "installed"] == b"isolated fixture"
    assert case.events[:3] == [
        ("sync", False),
        ("seal", case.prepared_directory),
        ("inventory", case.prepared_directory),
    ]
    written_paths = [entry.args[0] for entry in case.publish.call_args_list]
    assert written_paths == (
        [case.marker, case.installer_marker]
        if cache_mode in {"accepted", "publish-refused"}
        else [case.marker]
    )
    if cache_mode == "accepted":
        retained = unit.InstallerCacheReceipt.model_validate_json(
            case.blobs[case.installer_marker]
        )
        assert (
            retained.fingerprint,
            retained.environment,
            retained.runtime,
            retained.inventory_digest,
        ) == (
            "9" * 64,
            _IDENTITY.digest,
            _RUNTIME_NAME,
            _INSTALLER_INVENTORY,
        )
    else:
        assert case.installer_marker not in case.blobs


def test_failed_environment_receipt_write_discards_stage(workflow):
    case = workflow
    case.state.installer = True
    case.publish.side_effect = OSError("environment receipt unwritable")

    result = case.provision()

    assert result == unit.EnvironmentResult(
        "unavailable", reason="environment receipt unwritable"
    )
    assert [call.args[0] for call in case.publish.call_args_list] == [case.marker]
    assert case.installer_marker not in case.blobs
    assert case.events[-1] == ("discard", case.staged)
    assert case.staged not in case.directories and case.marker not in case.blobs


@pytest.mark.parametrize(
    "state",
    [
        "exact",
        "missing-receipt",
        "different-receipt",
        "lock-drift",
        "policy-drift",
        "tool-drift",
        "observation-error",
    ],
)
def test_validate_environment_rechecks_receipt_and_current_identity(workflow, state):
    case = workflow
    expected = _prepared(case)

    def observed(cache, identity, *, filesystem):
        assert (cache, identity) == (case.marker.parents[1], _IDENTITY)
        if state == "lock-drift":
            case.state.identity = identity.model_copy(update={"lock_digest": "a" * 64})
        if state == "policy-drift":
            case.state.identity = identity.model_copy(
                update={"policy_digest": "b" * 64}
            )
        if state == "tool-drift":
            case.state.identity = identity.model_copy(
                update={
                    "tools": _TOOLS.model_copy(update={"installer_digest": "c" * 64})
                }
            )
        if state == "observation-error":
            raise OSError("observation lost")
        if state == "different-receipt":
            return replace(
                expected,
                receipt=expected.receipt.model_copy(
                    update={"inventory_digest": "0" * 64}
                ),
            )
        return None if state == "missing-receipt" else expected

    case.cached.side_effect = observed

    result = case.validate(expected)

    if state == "exact":
        assert result == unit.EnvironmentResult("ready", expected)
    else:
        assert result.status == "stale" and result.prepared is None
        assert result.reason == (
            "observation lost"
            if state == "observation-error"
            else "The exact environment receipt or inventory changed."
        )
    case.sync.assert_not_called()
    case.publish.assert_not_called()


@pytest.mark.parametrize("failure", ["repository", "tool-command"])
def test_external_observation_failure_reports_unavailable_or_stale(workflow, failure):
    case = workflow
    error = (
        GitCommandError("read-tree", b"repository unavailable")
        if failure == "repository"
        else CalledProcessError(1, "uv")
    )
    case.identify.side_effect = error

    assert case.provision() == unit.EnvironmentResult("unavailable", reason=str(error))
    assert case.validate(_prepared(case)) == unit.EnvironmentResult(
        "stale", reason=str(error)
    )
    case.sync.assert_not_called()
    case.publish.assert_not_called()


def test_unconfirmed_receipt_publication_preserves_the_referenced_runtime(workflow):
    case = workflow

    def interrupted(path, content):
        case.write_receipt(path, content)
        raise unit.PublicationUnconfirmed("receipt directory sync failed")

    case.publish.side_effect = interrupted
    assert case.provision() == unit.EnvironmentResult(
        "unavailable", reason="receipt directory sync failed"
    )
    receipt = unit.EnvironmentReceipt.model_validate_json(case.blobs[case.marker])
    assert receipt.runtime == case.staged.name
    assert case.staged in case.directories
    assert ("discard", case.staged) not in case.events


def test_stage_cleanup_refusal_keeps_the_unavailable_outcome(workflow):
    case = workflow
    case.sync.side_effect = OSError("fixture installer failed")
    case.filesystem.discard = Mock(
        side_effect=unit.ProvisionUnavailable("The cache scratch path changed.")
    )

    result = case.provision()

    assert result.status == "unavailable" and result.prepared is None
    assert "fixture installer failed" in result.reason
    assert (
        "Cache cleanup could not be confirmed: The cache scratch path changed."
        in result.reason
    )
    assert case.staged in case.directories
    case.publish.assert_not_called()


def test_prepare_cli_keeps_shared_planning_and_reports_offline_evidence(
    tmp_path, monkeypatch
):
    root = tmp_path / "worktree"
    installation, binding = seed_capture_authority(root)
    repo = installation.repository
    project = root / "pyproject.toml"
    project.write_text('[project]\nname = "fixture"\n')
    repo.land_source({project.name: project.read_bytes()})
    current = preflight_policy(installation)
    assert current.policy is not None
    assert current.policy.config.test.prepare_network == "deny"

    def repository(path, ref):
        assert path == root and ref in {PLANNING, "refs/heads/aitm-prepare-probe"}
        return repo

    monkeypatch.setattr(init, "Repository", repository)
    monkeypatch.setattr(test_prepare, "Repository", repository)
    monkeypatch.chdir(root)
    planning = repo.tip()
    pending = repo.publish(
        PLANNING_REMOTE, PLANNING, {".aitm/README.md": b"Concurrent planning bytes.\n"}
    )
    receipt = unit.EnvironmentReceipt(
        identity=_IDENTITY, runtime=_RUNTIME_NAME, inventory_digest=_INVENTORY
    )
    prepared = unit.PreparedEnvironment(tmp_path / "prepared", receipt)
    responses = iter(
        [
            (
                False,
                unit.EnvironmentResult("unavailable", reason="network policy denied"),
            ),
            (
                True,
                unit.EnvironmentResult("unavailable", reason="installer cache absent"),
            ),
            (True, unit.EnvironmentResult("ready", prepared)),
        ]
    )

    def provision(owner, selected, policy, capture, *, offline):
        expected_offline, response = next(responses)
        assert owner == installation and selected.identity == binding.identity
        assert policy.config.test.prepare_network == "deny"
        assert (
            capture.source_directory / project.name
        ).read_bytes() == project.read_bytes()
        assert offline is expected_offline
        return response

    monkeypatch.setattr(test_prepare, "provision", provision)
    arguments = (
        "test",
        "prepare",
        str(binding.scope.story),
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )

    def cli(expected_exit, *args):
        result = CliRunner().invoke(build_cli(), ["--json", *arguments, *args])
        assert result.exit_code == expected_exit, (result.stdout, result.exception)
        assert repo.tip() == planning
        assert repo.remotes[repo.routes[PLANNING_REMOTE]][PLANNING] == pending
        return json.loads(result.stdout)

    denied = cli(5)
    assert denied["local"] == "unavailable"
    assert any("aitm test prepare 16" in line for line in denied["evidence"])
    assert any("network policy denied" in line for line in denied["evidence"])
    offline = cli(5, "--offline")
    assert offline["local"] == "unavailable"
    assert any("--offline" in line for line in offline["evidence"])
    assert any("installer cache absent" in line for line in offline["evidence"])
    ready = cli(0, "--offline")
    assert ready["local"] == "completed"
    assert json.loads(ready["evidence"][0]) == {
        "environment": str(prepared.directory),
        "identity": receipt.identity.digest,
        "inventory": receipt.inventory_digest,
    }
