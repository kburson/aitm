"""Decisions about reusing, staging, and publishing a verified environment."""

from contextlib import contextmanager
from dataclasses import replace
from subprocess import CalledProcessError
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.verification import CapturedInputs, CaptureManifest
from aitm_core.store.objects import GitCommandError
from aitm_core.verification import provision as unit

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

    def identify(owner, checkout, resolved_policy, observed_inputs):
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

    def read_back(actual_cache, identity):
        assert state.guarded and (actual_cache, identity) == (cache, _IDENTITY)
        return state.cached

    def stage(*, prefix, dir):
        assert state.guarded and prefix == "environment-" and dir == cache / "runtime"
        staged.mkdir(mode=0o700)
        return str(staged)

    def sync(tools, observed_inputs, environment, scratch, *, offline):
        assert state.guarded
        assert (tools, observed_inputs, environment) == (
            _TOOLS,
            inputs,
            prepared_directory,
        )
        assert scratch.parent == staged and scratch.is_dir()
        events.append(("sync", offline))
        environment.mkdir()
        (environment / "installed").write_bytes(b"isolated fixture")
        if offline:
            assert (scratch / "uv-cache" / "wheel").read_bytes() == b"installer cache"
        if state.installer:
            (scratch / "uv-cache").mkdir()
            (scratch / "uv-cache" / "wheel").write_bytes(b"installer cache")

    def seal(path):
        assert path == prepared_directory and (path / "installed").is_file()
        events.append(("seal", path))

    def inventory(path, tools):
        assert (path, tools) == (prepared_directory, _TOOLS)
        assert (path / "installed").read_bytes() == b"isolated fixture"
        events.append(("inventory", path))
        return _INVENTORY

    def relocate(path, destination):
        assert destination == staged / "installer-cache"
        assert (path / "wheel").read_bytes() == b"installer cache"
        path.rename(destination)

    def installer_inventory(path):
        assert path == staged / "installer-cache"
        assert (path / "wheel").read_bytes() == b"installer cache"
        return _INSTALLER_INVENTORY

    def publish(path, document):
        assert state.guarded and path in (marker, installer_marker)
        events.append(("publish", path, document))
        write_receipt(path, document)

    def write_receipt(path, document):
        assert path in (marker, installer_marker)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(unit.rfc8785.dumps(document))

    def discard(path):
        assert path == staged
        events.append(("discard", path))
        unit.shutil.rmtree(path)

    identify_spy = Mock(side_effect=identify)
    cached_spy = Mock(side_effect=read_back)
    sync_spy = Mock(side_effect=sync)
    publish_spy = Mock(side_effect=publish)
    copy = Mock(side_effect=AssertionError("unexpected cached installer copy"))
    for name, value in {
        "_identify": identify_spy,
        "state_directory": state_directory,
        "_lock": lock,
        "_cached": cached_spy,
        "_installer_marker": Mock(return_value=installer_marker),
        "mkdtemp": stage,
        "_sync": sync_spy,
        "_copy_installer": copy,
        "_seal": seal,
        "_inventory": Mock(side_effect=inventory),
        "_relocate_installer": Mock(side_effect=relocate),
        "_installer_inventory": Mock(side_effect=installer_inventory),
        "_atomic_write": publish_spy,
        "_discard": discard,
    }.items():
        monkeypatch.setattr(unit, name, value)
    return SimpleNamespace(
        state=state,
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
            installation, binding, policy, inputs, **kwargs
        ),
        validate=lambda prepared: unit.validate_environment(
            installation, binding, policy, inputs, prepared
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
    assert not case.staged.exists()
    assert not case.marker.exists()


def test_provision_refuses_cache_hit_if_capture_changes_during_readback(workflow):
    case = workflow
    case.state.cached = _prepared(case)

    def stale_read(*args):
        result = case.inside_readback(*args)
        case.state.identity = _CHANGED
        return result

    case.cached.side_effect = stale_read

    result = case.provision()

    assert (
        result.status == "unavailable"
        and "changed during cache readback" in result.reason
    )
    case.sync.assert_not_called()
    assert not case.marker.exists()


@pytest.mark.parametrize("source", ["policy", "explicit"])
@pytest.mark.parametrize("artifact", ["absent", "corrupt", "verified"])
def test_offline_provision_requires_readable_exact_installer_cache(
    workflow, source, artifact
):
    case = workflow
    if source == "policy":
        case.policy.config.test.prepare_network = "deny"
    if artifact != "absent":
        case.installer_marker.parent.mkdir(parents=True)
        case.installer_marker.write_text("pinned installer marker")

        def copy_installer(_cache, _marker, destination):
            if artifact == "corrupt":
                return False
            destination.mkdir()
            (destination / "wheel").write_bytes(b"installer cache")
            return True

        case.copy.side_effect = copy_installer

    result = case.provision(offline=source == "explicit")

    if artifact == "verified":
        assert result == unit.EnvironmentResult("ready", _prepared(case))
        assert case.events[0] == ("sync", True)
        assert case.marker.is_file()
        unit._relocate_installer.assert_not_called()
        unit._installer_inventory.assert_not_called()
        assert [entry.args[0] for entry in case.publish.call_args_list] == [case.marker]
        assert case.installer_marker.read_text() == "pinned installer marker"
    else:
        assert result.status == "unavailable"
        expected = "unavailable offline" if artifact == "absent" else "failed readback"
        assert expected in result.reason
        case.sync.assert_not_called()
        assert not case.staged.exists() and not case.marker.exists()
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

    def before_sync(*_):
        case.state.identity = _CHANGED
        return True

    def after_inventory(*_):
        case.state.identity = _CHANGED
        return _INVENTORY

    if changed == "before-sync":
        case.installer_marker.parent.mkdir(parents=True)
        case.installer_marker.write_text("installed")
        case.copy.side_effect = before_sync
    elif changed == "after-inventory":
        unit._inventory.side_effect = after_inventory
    else:
        case.sync.side_effect = unit.ProvisionUnavailable("locked installer refused")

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
    assert not case.staged.exists() and not case.marker.exists()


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
        unit._relocate_installer.side_effect = ValueError("cache cannot be relocated")
    elif cache_mode == "inventory-refused":
        unit._installer_inventory.side_effect = OSError("cache cannot be verified")
    elif cache_mode == "publish-refused":

        def publish(path, document):
            if path == case.installer_marker:
                raise OSError("optional installer marker unwritable")
            case.write_receipt(path, document)

        case.publish.side_effect = publish

    result = case.provision()

    assert result == unit.EnvironmentResult("ready", _prepared(case))
    assert (
        unit.EnvironmentReceipt.model_validate_json(case.marker.read_bytes())
        == result.prepared.receipt
    )
    assert case.publish.call_args_list[0].args[1]["schema"] == (
        "aitm.prepared-environment/v1"
    )
    assert (case.prepared_directory / "installed").read_bytes() == b"isolated fixture"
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
            case.installer_marker.read_bytes()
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
        assert not case.installer_marker.exists()


def test_failed_environment_receipt_write_discards_stage(workflow):
    case = workflow
    case.publish.side_effect = OSError("environment receipt unwritable")

    result = case.provision()

    assert result == unit.EnvironmentResult(
        "unavailable", reason="environment receipt unwritable"
    )
    assert case.events[-1] == ("discard", case.staged)
    assert not case.staged.exists() and not case.marker.exists()


@pytest.mark.parametrize(
    "state",
    [
        "exact",
        "missing-receipt",
        "different-receipt",
        "identity-drift",
        "observation-error",
    ],
)
def test_validate_environment_rechecks_receipt_and_current_identity(workflow, state):
    case = workflow
    expected = _prepared(case)

    def observed(cache, identity):
        assert (cache, identity) == (case.marker.parents[1], _IDENTITY)
        if state == "identity-drift":
            case.state.identity = _CHANGED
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
