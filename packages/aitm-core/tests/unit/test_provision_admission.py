"""Qualify captured dependency admission and the isolated installer command."""

import errno
import fcntl
import os
import tomllib
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from hashlib import sha256
from stat import S_IMODE
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.config import CommittedFile, PolicySnapshot
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.config import CommittedConfig
from aitm_core.models.verification import CapturedInput, CapturedInputs, CaptureManifest
from aitm_core.verification import provision, uv
from aitm_core.verification.lanes import ProcessLaunch
from aitm_core.verification.process import ProcessResult
from tests.support.c07 import WORKFLOW, WORKFLOW_BYTES, installation, settings_at
from tests.support.planning_repository import DiscardRepository

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
POLICY = SourceSnapshot(commit="c" * 40, tree="d" * 40)
LOCK_DIGEST = "1" * 64
PROJECT_DIGEST = "2" * 64
WHEEL_DIGEST = "3" * 64
INSTALLER_BYTES = b"pinned uv executable\n"
PYTHON_BYTES = b"pinned python executable\n"
WHEEL_URL = "https://files.example.test/fixture.whl"
COMPLETE_LOCK = f'''version = 1

[[package]]
name = "registry-wheel"
source = {{ registry = "https://index.example.test/simple" }}
wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}" }}]

[[package]]
name = "remote-wheel"
source = {{ url = "{WHEEL_URL}" }}
wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}" }}]

[[package]]
name = "local-wheel"
source = {{ path = "wheels/fixture.whl" }}
wheels = [{{ filename = "fixture.whl", hash = "sha256:{WHEEL_DIGEST}" }}]

[[package]]
name = "root-project"
source = {{ virtual = "." }}

[[package]]
name = "workspace-member"
source = {{ editable = "packages/member" }}
'''


@pytest.fixture
def authority(tmp_path):
    repository = DiscardRepository(tmp_path, {})
    installed = installation(repository, repository.genesis.revision)
    binding = Binding(
        identity="fixture-binding",
        generation=1,
        anchor=installed.store,
        scope=StoryRef(story=639),
        purpose="implementation",
        session="fixture-session",
        worktree=str(tmp_path),
        git_directory=str(tmp_path / ".git"),
        planning=SourceSnapshot(
            commit=repository.current.revision, tree=repository.current.tree
        ),
        paths=(),
        attempt="fixture-attempt",
        branch="refs/heads/fixture",
        source=SOURCE,
    )
    settings = settings_at(repository.genesis.revision)
    policy = PolicySnapshot(
        revision=POLICY.commit,
        tree=POLICY.tree,
        source=CommittedFile(".aitm.toml", settings.encode()),
        workflow=CommittedFile(WORKFLOW, WORKFLOW_BYTES),
        config=CommittedConfig.model_validate(tomllib.loads(settings)),
        routing=installed.routing,
        proposed_routing=installed.routing,
    )
    return installed, binding, policy


@pytest.fixture
def captured(tmp_path, authority):
    installed, binding, policy = authority
    manifest = CaptureManifest(
        authority_store=installed.store.store_uuid,
        story=639,
        attempt="fixture-attempt",
        binding=binding.identity,
        generation=binding.generation,
        branch="refs/heads/fixture",
        source=SOURCE,
        policy=POLICY,
        policy_digest=policy.source.digest,
        declarations=(),
        output_roots=(),
        entries=tuple(
            CapturedInput(path=path, origin="tracked", digest=digest, executable=False)
            for path, digest in (
                ("packages/member/pyproject.toml", "4" * 64),
                ("pyproject.toml", PROJECT_DIGEST),
                ("uv.lock", LOCK_DIGEST),
                ("wheels/fixture.whl", WHEEL_DIGEST),
                ("wheels/not-a-wheel.zip", WHEEL_DIGEST),
            )
        ),
    )
    inputs = CapturedInputs(tmp_path / "capture", manifest)
    inputs.source_directory.mkdir(parents=True)
    (inputs.source_directory / "uv.lock").write_text(COMPLETE_LOCK)
    return inputs


def test_lock_admits_pinned_registry_url_local_wheel_and_workspace(captured):
    assert provision._lock_inputs(captured) == (PROJECT_DIGEST, LOCK_DIGEST)


@pytest.mark.parametrize("missing", ["pyproject.toml", "uv.lock"])
def test_lock_requires_both_project_and_lock_in_the_capture(captured, missing):
    entries = tuple(
        entry for entry in captured.manifest.entries if entry.path != missing
    )
    capture = replace(
        captured, manifest=captured.manifest.model_copy(update={"entries": entries})
    )
    with pytest.raises(
        provision.ProvisionUnavailable, match="requires pyproject.toml and uv.lock"
    ):
        provision._lock_inputs(capture)


@pytest.mark.parametrize(
    "inventory",
    [
        pytest.param(
            'version = 2\npackage = [{ source = { virtual = "." } }]',
            id="unsupported-version",
        ),
        pytest.param(
            'version = 1\npackage = { source = { virtual = "." } }', id="not-a-list"
        ),
        pytest.param("version = 1\npackage = []", id="empty"),
    ],
)
def test_lock_rejects_unsupported_inventory(captured, inventory):
    (captured.source_directory / "uv.lock").write_text(inventory)
    with pytest.raises(
        provision.ProvisionUnavailable, match="no supported package inventory"
    ):
        provision._lock_inputs(captured)


@pytest.mark.parametrize(
    ("declaration", "reason"),
    [
        pytest.param(
            'package = ["fixture"]', "unsupported source", id="scalar-package"
        ),
        pytest.param(
            'package = [{ source = "editable" }]',
            "unsupported source",
            id="scalar-source",
        ),
        pytest.param(
            "package = [{ source = {} }]", "unsupported source", id="empty-source"
        ),
        pytest.param(
            'package = [{ source = { virtual = ".", editable = "." } }]',
            "unsupported source",
            id="ambiguous-source",
        ),
        pytest.param(
            "package = [{ source = { editable = 1 } }]",
            "invalid source",
            id="numeric-source",
        ),
        pytest.param(
            'package = [{ source = { virtual = "." }, wheels = {} }]',
            "invalid wheel inventory",
            id="non-list-wheels",
        ),
        pytest.param(
            'package = [{ source = { git = "https://example.test/fixture" } }]',
            "outside captured wheel or workspace sources",
            id="git-source",
        ),
        pytest.param(
            'package = [{ source = { editable = "packages/omitted" } }]',
            "outside captured wheel or workspace sources",
            id="uncaptured-member",
        ),
    ],
)
def test_lock_refuses_invalid_package_declarations(captured, declaration, reason):
    (captured.source_directory / "uv.lock").write_text(f"version = 1\n{declaration}")
    with pytest.raises(provision.ProvisionUnavailable, match=reason):
        provision._lock_inputs(captured)


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(
            'registry = "file:///fixture"', id="unsupported-registry-protocol"
        ),
        pytest.param('url = "https:///fixture.whl"', id="missing-wheel-host"),
    ],
)
def test_lock_refuses_unsupported_registry_or_remote_wheel_origin(captured, source):
    (captured.source_directory / "uv.lock").write_text(
        f'''version = 1
[[package]]
source = {{ {source} }}
wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}" }}]
'''
    )
    with pytest.raises(
        provision.ProvisionUnavailable, match="registry or wheel URL is unsupported"
    ):
        provision._lock_inputs(captured)


@pytest.mark.parametrize(
    "source",
    [
        pytest.param('registry = "https://index.example.test/simple"', id="registry"),
        pytest.param(f'url = "{WHEEL_URL}"', id="url"),
    ],
)
def test_lock_rejects_a_later_wheel_without_a_hash(captured, source):
    (captured.source_directory / "uv.lock").write_text(
        f"""version = 1
[[package]]
source = {{ {source} }}
wheels = [
    {{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}" }},
    {{ url = "https://files.example.test/other.whl" }},
]
"""
    )
    with pytest.raises(
        provision.ProvisionUnavailable, match="lacks its exact artifact hash"
    ):
        provision._lock_inputs(captured)


@pytest.mark.parametrize(
    "wheel_inventory",
    [
        pytest.param("", id="no-artifacts"),
        pytest.param('wheels = ["fixture.whl"]', id="scalar-artifact"),
        pytest.param(f'wheels = [{{ url = "{WHEEL_URL}" }}]', id="missing-hash"),
        pytest.param(
            f'wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:abcd" }}]',
            id="malformed-hash",
        ),
        pytest.param(
            f'wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}00" }}]',
            id="long-hash",
        ),
        pytest.param(
            f'wheels = [{{ url = "{WHEEL_URL}", hash = "sha256:{"A" * 64}" }}]',
            id="uppercase-hash",
        ),
        pytest.param(
            f'wheels = [{{ hash = "sha256:{WHEEL_DIGEST}" }}]',
            id="missing-artifact-url",
        ),
        pytest.param(
            f'wheels = [{{ url = "file:///fixture.whl", hash = "sha256:{WHEEL_DIGEST}" }}]',
            id="unsupported-artifact-protocol",
        ),
    ],
)
def test_lock_requires_exact_remote_wheel_artifacts(captured, wheel_inventory):
    (captured.source_directory / "uv.lock").write_text(
        f"""version = 1
[[package]]
source = {{ registry = "https://index.example.test/simple" }}
{wheel_inventory}
"""
    )
    with pytest.raises(
        provision.ProvisionUnavailable, match="lacks its exact artifact hash"
    ):
        provision._lock_inputs(captured)


@pytest.mark.parametrize(
    ("path", "filename", "digest"),
    [
        pytest.param(
            "wheels/omitted.whl", "omitted.whl", WHEEL_DIGEST, id="uncaptured-wheel"
        ),
        pytest.param(
            "wheels/not-a-wheel.zip",
            "not-a-wheel.zip",
            WHEEL_DIGEST,
            id="non-wheel-extension",
        ),
        pytest.param(
            "wheels/fixture.whl", "wrong.whl", WHEEL_DIGEST, id="wrong-filename"
        ),
        pytest.param("wheels/fixture.whl", "fixture.whl", "5" * 64, id="wrong-hash"),
    ],
)
def test_lock_requires_matching_captured_local_wheel(captured, path, filename, digest):
    (captured.source_directory / "uv.lock").write_text(
        f'''version = 1
[[package]]
source = {{ path = "{path}" }}
wheels = [{{ filename = "{filename}", hash = "sha256:{digest}" }}]
'''
    )
    with pytest.raises(
        provision.ProvisionUnavailable,
        match="local wheel is absent or its captured hash disagrees",
    ):
        provision._lock_inputs(captured)


@pytest.fixture
def tool_paths(tmp_path):
    installer = tmp_path / "uv-pinned"
    installer.write_bytes(INSTALLER_BYTES)
    python = tmp_path / "python-pinned"
    python.write_bytes(PYTHON_BYTES)
    return installer, python


def expected_tools(installer, python, fingerprint):
    return provision.ProvisionTools(
        installer=str(installer),
        installer_version="uv 1.2.3",
        installer_digest=sha256(INSTALLER_BYTES).hexdigest(),
        python=str(python),
        python_version="3.13.9 fixture",
        python_digest=sha256(PYTHON_BYTES).hexdigest(),
        platform=fingerprint,
    )


@pytest.fixture
def discovered_tools(monkeypatch, tool_paths):
    installer, python = tool_paths
    installer_link = installer.with_name("uv")
    installer_link.symlink_to(installer.name)
    python_link = python.with_name("python3")
    python_link.symlink_to(python.name)

    def which(binary):
        assert binary == "uv"
        return str(installer_link)

    def version(launch, stdout, stderr):
        assert launch.argv == (str(installer), "--version")
        assert launch.cwd == stdout.parent == stderr.parent
        assert launch.environment["HOME"] == str(launch.cwd)
        stdout.write_bytes(b" uv 1.2.3\n")
        return SimpleNamespace(finish=lambda: ProcessResult(0))

    @contextmanager
    def configure(abi):
        def config_var(name):
            assert name == "SOABI"
            return abi

        with monkeypatch.context() as tools:
            tools.setattr(uv, "which", which)
            tools.setattr(provision.sys, "executable", str(python_link))
            tools.setattr(provision.sys, "version", "3.13.9 fixture")
            tools.setattr(
                provision.sysconfig, "get_platform", lambda: "fixture-platform"
            )
            tools.setattr(provision.sysconfig, "get_config_var", config_var)
            tools.setattr(
                provision.platform, "libc_ver", lambda: ("fixture-libc", "1.0")
            )
            tools.setattr(
                provision.platform, "mac_ver", lambda: ("15.0", ("", "", ""), "arm64")
            )
            yield uv.NativeUvInstaller(version_process=SimpleNamespace(start=version))

    return configure


@pytest.mark.parametrize(
    ("abi", "fingerprint"),
    [
        (
            "cpython-313-fixture",
            "fixture-platform|cpython-313-fixture|fixture-libc 1.0|15.0",
        ),
        (None, "fixture-platform||fixture-libc 1.0|15.0"),
    ],
)
def test_tools_pin_resolved_executables_content_and_platform(
    discovered_tools, tool_paths, abi, fingerprint
):
    with discovered_tools(abi) as installer:
        actual = provision._tools(installer=installer)
    assert actual == expected_tools(*tool_paths, fingerprint)


def test_tools_refuse_missing_installed_uv(monkeypatch):
    monkeypatch.setattr(uv, "which", lambda binary: None)
    with pytest.raises(
        provision.ProvisionUnavailable, match="installed uv tool is unavailable"
    ):
        provision._tools()


@pytest.fixture
def applicable(monkeypatch, authority, captured):
    def configure(current):
        def check(installation, binding, policy, inputs):
            assert (installation, binding, policy, inputs) == (*authority, captured)
            return current

        monkeypatch.setattr(provision, "capture_applicable", check)

    return configure


def test_identity_binds_the_exact_capture_policy_project_lock_and_tools(
    authority, captured, applicable, discovered_tools, tool_paths
):
    applicable(True)
    with discovered_tools(None) as installer:
        actual = provision._identify(*authority, captured, installer=installer)
    assert actual == provision.EnvironmentIdentity(
        capture=sha256(captured.manifest.content).hexdigest(),
        source=SOURCE,
        project_digest=PROJECT_DIGEST,
        lock_digest=LOCK_DIGEST,
        policy=POLICY,
        policy_digest=sha256(authority[2].source.content).hexdigest(),
        tools=expected_tools(*tool_paths, "fixture-platform||fixture-libc 1.0|15.0"),
    )


def test_provision_and_validate_share_the_selected_filesystem(
    authority, captured, applicable, discovered_tools, tool_paths, tmp_path, monkeypatch
):
    applicable(True)
    installed, binding, policy = authority
    cache = tmp_path / "cache"
    monkeypatch.setattr(provision, "_cache", lambda owner: cache)
    monkeypatch.setattr(provision, "CACHE_FILESYSTEM", Mock(spec_set=[]))
    lock_path = captured.source_directory / "uv.lock"
    lock_path.unlink()
    installer, python = tool_paths
    hashes = {installer: "6" * 64, python: "7" * 64}
    identity = provision.EnvironmentIdentity(
        capture=captured.manifest.digest,
        source=SOURCE,
        project_digest=PROJECT_DIGEST,
        lock_digest=LOCK_DIGEST,
        policy=POLICY,
        policy_digest=policy.source.digest,
        tools=expected_tools(
            *tool_paths, "fixture-platform||fixture-libc 1.0|15.0"
        ).model_copy(
            update={
                "installer_digest": hashes[installer],
                "python_digest": hashes[python],
            }
        ),
    )
    receipt = provision.EnvironmentReceipt(
        identity=identity, runtime="environment-cached_01", inventory_digest="8" * 64
    )
    marker = cache / "environments" / f"{identity.digest}.json"
    directory = cache / "runtime" / receipt.runtime / "environment"
    filesystem = SimpleNamespace(
        read=Mock(return_value=COMPLETE_LOCK.encode()),
        hash_file=Mock(side_effect=hashes.__getitem__),
        lock=Mock(return_value=nullcontext()),
        read_receipt=Mock(return_value=receipt.model_dump_json(by_alias=True).encode()),
        is_canonical=Mock(return_value=True),
        inventory=Mock(return_value=receipt.inventory_digest),
    )
    prepared = provision.PreparedEnvironment(directory, receipt)
    with discovered_tools(None) as selected_installer:
        assert provision.provision(
            *authority, captured, filesystem=filesystem, installer=selected_installer
        ) == (provision.EnvironmentResult("ready", prepared))
        assert provision.validate_environment(
            installed,
            binding,
            policy,
            captured,
            prepared,
            filesystem=filesystem,
            installer=selected_installer,
        ) == provision.EnvironmentResult("ready", prepared)
    assert filesystem.read.call_args_list == [call(lock_path)] * 4
    assert filesystem.hash_file.call_args_list == [call(installer), call(python)] * 4
    assert filesystem.read_receipt.call_args_list == [call(marker)] * 2
    filesystem.lock.assert_called_once_with(marker)
    assert filesystem.inventory.call_args_list == [call(directory, str(python))] * 2


def test_identity_refuses_stale_capture_before_examining_its_lock_or_tools(
    authority, captured, applicable, monkeypatch
):
    applicable(False)
    monkeypatch.setattr(provision, "_tools", lambda **_: pytest.fail("tools examined"))
    (captured.source_directory / "uv.lock").unlink()
    with pytest.raises(
        provision.ProvisionUnavailable, match="source, inputs or policy are stale"
    ):
        provision._identify(*authority, captured)


def test_lock_is_private_exclusive_and_released_after_failure(tmp_path):
    marker = tmp_path / "fresh" / "receipt.json"
    lock_file = marker.with_suffix(".lock")
    with pytest.raises(RuntimeError, match="candidate failed"):
        with provision.CACHE_FILESYSTEM.lock(marker):
            assert S_IMODE(marker.parent.stat().st_mode) == 0o700
            assert S_IMODE(lock_file.stat().st_mode) == 0o600
            assert not marker.exists()
            with lock_file.open("r+b") as contender:
                with pytest.raises(BlockingIOError):
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
            raise RuntimeError("candidate failed")
    with lock_file.open("r+b") as contender:
        fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_lock_refuses_a_symlink_without_entering_critical_section(tmp_path):
    marker = tmp_path / "receipt.json"
    target = tmp_path / "existing"
    target.write_bytes(b"preserve existing content")
    marker.with_suffix(".lock").symlink_to(target)
    with pytest.raises(OSError) as error:
        with provision.CACHE_FILESYSTEM.lock(marker):
            pytest.fail("lock followed a symlink")
    assert error.value.errno == errno.ELOOP
    assert target.read_bytes() == b"preserve existing content"


@pytest.mark.parametrize(
    ("offline", "outcome", "expected_error"),
    [
        pytest.param(False, ProcessResult(0), None, id="online"),
        pytest.param(True, ProcessResult(0), None, id="offline"),
        pytest.param(True, ProcessResult(12), "exit 12", id="installer-failed"),
        pytest.param(True, ProcessResult(0, "timeout"), "timeout", id="timeout"),
        pytest.param(
            True, ProcessResult(0, "output-limit"), "output-limit", id="output-limit"
        ),
    ],
)
def test_sync_uses_only_the_pinned_command_and_isolated_environment(
    tmp_path, captured, tool_paths, monkeypatch, offline, outcome, expected_error
):
    installer, python = tool_paths
    environment = tmp_path / "candidate"
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setenv("UV_INDEX", "https://ambient.example.test/simple")
    monkeypatch.setenv("VIRTUAL_ENV", str(tmp_path / "ambient-env"))
    commands = []

    def start(launch, stdout, stderr):
        assert stdout.parent == stderr.parent
        assert stdout.parent.parent == scratch
        commands.append(launch)
        stderr.write_bytes(b"fixture diagnostic")
        return SimpleNamespace(finish=lambda: outcome)

    adapter = uv.NativeUvInstaller(sync_process=SimpleNamespace(start=start))
    if expected_error:
        with pytest.raises(
            provision.ProvisionUnavailable,
            match=f"Locked uv provisioning failed.*{expected_error}",
        ) as caught:
            adapter.prepare_locked(
                installer,
                python,
                captured.source_directory,
                environment,
                scratch,
                offline=offline,
            )
        assert "fixture diagnostic" not in str(caught.value)
    else:
        adapter.prepare_locked(
            installer,
            python,
            captured.source_directory,
            environment,
            scratch,
            offline=offline,
        )
    assert commands == [
        ProcessLaunch(
            (
                str(installer),
                "--no-config",
                "sync",
                "--locked",
                "--no-build",
                "--no-install-workspace",
                "--no-editable",
                "--no-python-downloads",
                "--link-mode",
                "copy",
                "--python",
                str(python),
                *(("--offline",) if offline else ()),
            ),
            captured.source_directory,
            {
                "PATH": os.defpath,
                "HOME": str(scratch),
                "XDG_CONFIG_HOME": str(scratch),
                "TMPDIR": str(scratch),
                "UV_PROJECT_ENVIRONMENT": str(environment),
                "UV_CACHE_DIR": str(scratch / "uv-cache"),
            },
        )
    ]
    assert not list(scratch.iterdir())
