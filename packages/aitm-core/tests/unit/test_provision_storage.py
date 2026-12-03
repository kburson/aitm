"""Fence prepared environments and installer artifacts at the filesystem boundary."""

import json
import os
from collections.abc import Iterator
from hashlib import sha256
from pathlib import Path
from stat import S_IMODE
from unittest.mock import Mock

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.verification import CapturedInput, CapturedInputs, CaptureManifest
from aitm_core.verification import provision as storage


def _digest(value: object) -> str:
    # Fixture paths are ASCII and numbers are integers, so this is canonical JSON.
    return sha256(
        json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()


@pytest.fixture
def identity(tmp_path: Path) -> storage.EnvironmentIdentity:
    python = tmp_path.resolve() / "pinned-python"
    python.write_bytes(b"interpreter fixture")
    return storage.EnvironmentIdentity(
        capture="a" * 64,
        source=SourceSnapshot(commit="1" * 40, tree="2" * 40),
        project_digest="b" * 64,
        lock_digest="c" * 64,
        policy=SourceSnapshot(commit="3" * 40, tree="4" * 40),
        policy_digest="d" * 64,
        tools=storage.ProvisionTools(
            installer=str(python.with_name("pinned-uv")),
            installer_version="uv fixture",
            installer_digest="e" * 64,
            python=str(python),
            python_version="Python fixture",
            python_digest=sha256(b"interpreter fixture").hexdigest(),
            platform="platform fixture",
        ),
    )


@pytest.fixture
def environment(
    tmp_path: Path, identity: storage.EnvironmentIdentity
) -> Iterator[Path]:
    root = tmp_path.resolve() / "cache/runtime/environment-fixture1/environment"
    (root / "bin").mkdir(parents=True)
    (root / "lib").mkdir()
    (root / "bin/python").symlink_to(identity.tools.python)
    (root / "bin/runner").write_bytes(b"script fixture")
    (root / "bin/runner").chmod(0o751)
    (root / "lib/settings").write_bytes(b"package fixture")
    (root / "lib-alias").symlink_to("lib", target_is_directory=True)
    (root / "pyvenv.cfg").write_bytes(b"config fixture")
    yield root
    for directory in (root, root / "bin", root / "lib"):
        if directory.is_dir():
            directory.chmod(0o700)


def _environment_digest(python: str) -> str:
    return _digest(
        (
            ("bin", "directory", 0o555),
            ("bin/python", "link", python),
            ("bin/runner", "file", 0o555, sha256(b"script fixture").hexdigest()),
            ("lib", "directory", 0o555),
            ("lib-alias", "link", "lib"),
            ("lib/settings", "file", 0o444, sha256(b"package fixture").hexdigest()),
            ("pyvenv.cfg", "file", 0o444, sha256(b"config fixture").hexdigest()),
        )
    )


@pytest.fixture
def artifact(tmp_path: Path) -> Path:
    root = tmp_path.resolve() / "cache/runtime/environment-fixture1/installer-cache"
    (root / "wheels").mkdir(parents=True)
    (root / "wheels").chmod(0o750)
    wheel = root / "wheels/fixture.whl"
    wheel.write_bytes(b"wheel fixture")
    wheel.chmod(0o640)
    (root / "alias.whl").symlink_to("wheels/fixture.whl")
    return root


def _artifact_digest(*, include_link: bool = True) -> str:
    contents = (
        ("wheels", "directory", 0o750),
        ("wheels/fixture.whl", "file", 0o640, sha256(b"wheel fixture").hexdigest()),
    )
    if include_link:
        contents = (("alias.whl", "link", "wheels/fixture.whl"), *contents)
    return _digest(contents)


def test_walk_refuses_a_symlink_root(tmp_path: Path, artifact: Path) -> None:
    alias = tmp_path / "linked-root"
    alias.symlink_to(artifact, target_is_directory=True)

    with pytest.raises(storage.ProvisionUnavailable, match="not a real directory"):
        storage.CACHE_FILESYSTEM.installer_inventory(alias)


def test_walk_propagates_directory_read_failure(
    artifact: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Permission-based scandir errors are unreliable under a privileged test runner.
    original_walk = os.walk

    def unreadable(path, *, onerror=None, **options):
        if path == artifact:
            onerror(PermissionError("fixture directory is unreadable"))
        return original_walk(path, onerror=onerror, **options)

    with monkeypatch.context() as filesystem:
        filesystem.setattr(os, "walk", unreadable)
        with pytest.raises(PermissionError, match="fixture directory is unreadable"):
            storage.CACHE_FILESYSTEM.installer_inventory(artifact)


def test_seal_records_exact_modes_bytes_and_permitted_symlinks(
    environment: Path, identity: storage.EnvironmentIdentity
) -> None:
    python = Path(identity.tools.python)
    python.chmod(0o640)

    storage.CACHE_FILESYSTEM.seal(environment)

    assert S_IMODE(environment.stat().st_mode) == 0o555
    assert S_IMODE(python.stat().st_mode) == 0o640
    assert storage.CACHE_FILESYSTEM.inventory(
        environment, identity.tools.python
    ) == _environment_digest(str(python))


@pytest.mark.parametrize(
    "defect",
    ("absolute-link", "external-link", "wrong-python", "wrong-parent", "wrong-name"),
)
def test_inventory_refuses_an_unqualified_link(
    environment: Path, identity: storage.EnvironmentIdentity, defect: str
) -> None:
    if defect == "absolute-link":
        (environment / "alias").symlink_to(environment / "lib/settings")
    elif defect == "external-link":
        target = Path(identity.tools.python)
        (environment / "alias").symlink_to(os.path.relpath(target, environment))
    elif defect == "wrong-parent":
        (environment / "python").symlink_to(identity.tools.python)
    elif defect == "wrong-name":
        (environment / "bin/other").symlink_to(identity.tools.python)
    else:
        (environment / "bin/python").unlink()
        (environment / "bin/python").symlink_to(environment / "bin/runner")
    storage.CACHE_FILESYSTEM.seal(environment)

    with pytest.raises(storage.ProvisionUnavailable, match="unqualified link"):
        storage.CACHE_FILESYSTEM.inventory(environment, identity.tools.python)


@pytest.mark.parametrize("relative", ("lib", "lib/settings"))
@pytest.mark.parametrize(
    "write_bit", (0o200, 0o020, 0o002), ids=["owner", "group", "other"]
)
def test_inventory_refuses_writable_entries(
    environment: Path,
    identity: storage.EnvironmentIdentity,
    relative: str,
    write_bit: int,
) -> None:
    storage.CACHE_FILESYSTEM.seal(environment)
    path = environment / relative
    path.chmod(S_IMODE(path.stat().st_mode) | write_bit)

    with pytest.raises(storage.ProvisionUnavailable, match="mutable or unsupported"):
        storage.CACHE_FILESYSTEM.inventory(environment, identity.tools.python)


def test_inventory_refuses_a_read_only_hardlink(
    environment: Path, identity: storage.EnvironmentIdentity, tmp_path: Path
) -> None:
    storage.CACHE_FILESYSTEM.seal(environment)
    os.link(environment / "lib/settings", tmp_path / "second-name")

    with pytest.raises(storage.ProvisionUnavailable, match="mutable or unsupported"):
        storage.CACHE_FILESYSTEM.inventory(environment, identity.tools.python)


@pytest.mark.parametrize("missing", (".", "pyvenv.cfg", "bin/python"))
def test_inventory_refuses_incomplete_environment(
    environment: Path, identity: storage.EnvironmentIdentity, missing: str
) -> None:
    if missing != ".":
        (environment / missing).unlink()
    storage.CACHE_FILESYSTEM.seal(environment)
    if missing == ".":
        environment.chmod(0o755)

    with pytest.raises(storage.ProvisionUnavailable, match="environment is incomplete"):
        storage.CACHE_FILESYSTEM.inventory(environment, identity.tools.python)


def test_seal_refuses_a_hardlink_without_changing_its_original(
    tmp_path: Path, environment: Path
) -> None:
    original = tmp_path / "external-dependency"
    original.write_bytes(b"shared bytes")
    original.chmod(0o640)
    os.link(original, environment / "lib/shared")

    with pytest.raises(storage.ProvisionUnavailable, match="linked dependency"):
        storage.CACHE_FILESYSTEM.seal(environment)

    assert original.read_bytes() == b"shared bytes"
    assert S_IMODE(original.stat().st_mode) == 0o640


def test_installer_marker_binds_artifact_inputs_across_policy_changes(
    tmp_path: Path, identity: storage.EnvironmentIdentity
) -> None:
    entry = CapturedInput(
        path="uv.lock", origin="tracked", digest="f" * 64, executable=False
    )
    manifest = CaptureManifest(
        authority_store="fixture",
        story=1,
        attempt="fixture",
        binding="fixture",
        generation=1,
        branch="refs/heads/fixture",
        source=identity.source,
        policy=identity.policy,
        policy_digest=identity.policy_digest,
        declarations=(),
        output_roots=(),
        entries=(entry,),
    )
    inputs = CapturedInputs(tmp_path / "capture", manifest)
    cache = tmp_path / "cache"
    fingerprint = _digest(
        [
            {"commit": "1" * 40, "tree": "2" * 40},
            identity.tools.model_dump(mode="json"),
            "b" * 64,
            "c" * 64,
            [
                {
                    "path": "uv.lock",
                    "origin": "tracked",
                    "digest": "f" * 64,
                    "executable": False,
                }
            ],
        ]
    )

    marker = storage._installer_marker(cache, identity, inputs)
    assert marker == cache / "installer" / f"{fingerprint}.json"
    changed_policy = SourceSnapshot(commit="5" * 40, tree="6" * 40)
    new_inputs = CapturedInputs(
        inputs.directory,
        manifest.model_copy(
            update={"policy": changed_policy, "policy_digest": "7" * 64}
        ),
    )
    new_identity = identity.model_copy(
        update={
            "policy": changed_policy,
            "policy_digest": "7" * 64,
            "capture": "8" * 64,
        }
    )
    assert storage._installer_marker(cache, new_identity, new_inputs) == marker

    changed_entry = entry.model_copy(update={"digest": "9" * 64})
    changed_inputs = CapturedInputs(
        inputs.directory, manifest.model_copy(update={"entries": (changed_entry,)})
    )
    assert storage._installer_marker(cache, identity, changed_inputs) != marker


@pytest.mark.parametrize("link", ("absolute-in-tree", "relative-outside"))
def test_installer_inventory_refuses_nonportable_links(
    tmp_path: Path, artifact: Path, link: str
) -> None:
    outside = tmp_path / "outside.whl"
    outside.write_bytes(b"unadmitted wheel")
    target = (
        artifact / "wheels/fixture.whl"
        if link == "absolute-in-tree"
        else os.path.relpath(outside, artifact)
    )
    (artifact / "bad-link").symlink_to(target)

    with pytest.raises(storage.ProvisionUnavailable, match="escapes its artifact"):
        storage.CACHE_FILESYSTEM.installer_inventory(artifact)


def test_installer_inventory_refuses_a_hardlink(artifact: Path) -> None:
    os.link(artifact / "wheels/fixture.whl", artifact / "second-name")

    with pytest.raises(storage.ProvisionUnavailable, match="cannot be copied safely"):
        storage.CACHE_FILESYSTEM.installer_inventory(artifact)


def test_relocation_rewrites_installer_links_to_the_moved_artifact(
    tmp_path: Path, artifact: Path
) -> None:
    link = artifact / "alias.whl"
    link.unlink()
    link.symlink_to(artifact / "wheels/fixture.whl")
    moved = tmp_path / "moved"

    storage.CACHE_FILESYSTEM.relocate_installer(artifact, moved)

    assert not artifact.exists()
    assert (moved / "alias.whl").readlink() == Path("wheels/fixture.whl")
    assert (moved / "alias.whl").read_bytes() == b"wheel fixture"
    assert storage.CACHE_FILESYSTEM.installer_inventory(moved) == _artifact_digest()


def test_relocation_refuses_to_publish_artifact_with_an_external_link(
    tmp_path: Path, artifact: Path
) -> None:
    outside = tmp_path / "outside.whl"
    outside.write_bytes(b"outside")
    (artifact / "external").symlink_to(outside)
    moved = tmp_path / "moved"

    with pytest.raises(storage.ProvisionUnavailable, match="escapes its artifact"):
        storage.CACHE_FILESYSTEM.relocate_installer(artifact, moved)

    assert not moved.exists()
    assert (artifact / "external").resolve(strict=True) == outside.resolve()


@pytest.mark.parametrize("kind", ("symlink", "hardlink"))
def test_read_receipt_refuses_a_nonprivate_name(tmp_path: Path, kind: str) -> None:
    original = tmp_path / "original.json"
    original.write_bytes(b"{}")
    path = tmp_path / "receipt.json"
    if kind == "symlink":
        path.symlink_to(original)
    else:
        os.link(original, path)

    with pytest.raises(storage.ProvisionUnavailable, match="private regular file"):
        storage.CACHE_FILESYSTEM.read_receipt(path)


def _alias_runtime(entry: Path) -> None:
    runtime = entry.parent
    moved = runtime.with_name("moved-runtime")
    runtime.rename(moved)
    runtime.symlink_to(moved, target_is_directory=True)


def _write_receipt(
    path: Path, receipt: storage.EnvironmentReceipt | storage.InstallerCacheReceipt
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(receipt.model_dump_json(by_alias=True))


@pytest.fixture
def receipts(
    environment: Path, identity: storage.EnvironmentIdentity
) -> tuple[Path, Path, storage.EnvironmentReceipt]:
    cache = environment.parents[2]
    receipt = storage.EnvironmentReceipt(
        identity=identity,
        runtime=environment.parent.name,
        inventory_digest=_environment_digest(identity.tools.python),
    )
    identity_digest = _digest(identity.model_dump(mode="json"))
    path = cache / "environments" / f"{identity_digest}.json"
    _write_receipt(path, receipt)
    return cache, path, receipt


@pytest.fixture
def installer_receipt(
    receipts: tuple[Path, Path, storage.EnvironmentReceipt], artifact: Path
) -> tuple[Path, storage.InstallerCacheReceipt]:
    cache, path, admitted = receipts
    marker = cache / "installer" / ("1" * 64 + ".json")
    receipt = storage.InstallerCacheReceipt(
        fingerprint=marker.stem,
        environment=path.stem,
        runtime=admitted.runtime,
        inventory_digest=_artifact_digest(),
    )
    _write_receipt(marker, receipt)
    return marker, receipt


def test_copy_installer_preserves_verified_bytes_modes_and_links(
    tmp_path: Path,
    artifact: Path,
    receipts: tuple[Path, Path, storage.EnvironmentReceipt],
    installer_receipt: tuple[Path, storage.InstallerCacheReceipt],
) -> None:
    cache, _, _ = receipts
    marker, _ = installer_receipt
    destination = tmp_path / "copied"

    assert (
        storage._copy_installer(
            cache, marker, destination, filesystem=storage.CACHE_FILESYSTEM
        )
        is True
    )

    assert (
        storage.CACHE_FILESYSTEM.installer_inventory(destination) == _artifact_digest()
    )
    assert storage.CACHE_FILESYSTEM.installer_inventory(artifact) == _artifact_digest()
    assert (destination / "alias.whl").readlink() == Path("wheels/fixture.whl")
    assert (destination / "alias.whl").read_bytes() == b"wheel fixture"


@pytest.mark.parametrize(
    "mismatch", ("fingerprint", "identity", "runtime", "alias", "inventory", "missing")
)
def test_copy_installer_refuses_an_unadmitted_source(
    tmp_path: Path,
    artifact: Path,
    receipts: tuple[Path, Path, storage.EnvironmentReceipt],
    installer_receipt: tuple[Path, storage.InstallerCacheReceipt],
    mismatch: str,
) -> None:
    cache, path, admitted = receipts
    marker, receipt = installer_receipt
    destination = tmp_path / "copied"
    if mismatch == "fingerprint":
        renamed = marker.with_name("2" * 64 + ".json")
        marker.rename(renamed)
        marker = renamed
    elif mismatch == "identity":
        foreign = admitted.identity.model_copy(update={"capture": "a0" * 32})
        _write_receipt(path, admitted.model_copy(update={"identity": foreign}))
    elif mismatch == "runtime":
        _write_receipt(
            path, admitted.model_copy(update={"runtime": "environment-foreign1"})
        )
    elif mismatch == "alias":
        (artifact / "alias.whl").unlink()
        _write_receipt(
            marker,
            receipt.model_copy(
                update={"inventory_digest": _artifact_digest(include_link=False)}
            ),
        )
        _alias_runtime(artifact)
    elif mismatch == "inventory":
        _write_receipt(
            marker, receipt.model_copy(update={"inventory_digest": "0" * 64})
        )
    else:
        marker.unlink()

    assert (
        storage._copy_installer(
            cache, marker, destination, filesystem=storage.CACHE_FILESYSTEM
        )
        is False
    )
    assert not destination.exists()
    assert (artifact / "wheels/fixture.whl").read_bytes() == b"wheel fixture"


@pytest.mark.parametrize("failure", ("drift", "partial-copy"))
def test_copy_installer_cleans_a_failed_destination(
    tmp_path: Path,
    artifact: Path,
    receipts: tuple[Path, Path, storage.EnvironmentReceipt],
    installer_receipt: tuple[Path, storage.InstallerCacheReceipt],
    failure: str,
) -> None:
    cache, _, _ = receipts
    marker, _ = installer_receipt
    destination = tmp_path / "copied"
    native = storage.CACHE_FILESYSTEM

    def faulty_copy(source, target):
        if failure == "partial-copy":
            target.mkdir()
            (target / "partial.whl").write_bytes(b"partial copy")
            raise OSError("copy failed after creating destination")
        native.copy_installer(source, target)
        (target / "wheels/fixture.whl").write_bytes(b"damaged copy")

    filesystem = Mock(wraps=native)
    filesystem.copy_installer.side_effect = faulty_copy
    assert (
        storage._copy_installer(cache, marker, destination, filesystem=filesystem)
        is False
    )

    assert not destination.exists()
    assert storage.CACHE_FILESYSTEM.installer_inventory(artifact) == _artifact_digest()


def test_cached_returns_the_exact_prepared_environment(
    environment: Path,
    identity: storage.EnvironmentIdentity,
    receipts: tuple[Path, Path, storage.EnvironmentReceipt],
) -> None:
    cache, _, receipt = receipts
    storage.CACHE_FILESYSTEM.seal(environment)

    assert storage._cached(cache, identity) == storage.PreparedEnvironment(
        environment, receipt
    )


@pytest.mark.parametrize("mismatch", ("identity", "alias", "inventory", "receipt"))
def test_cached_refuses_stale_or_invalid_readback(
    environment: Path,
    identity: storage.EnvironmentIdentity,
    receipts: tuple[Path, Path, storage.EnvironmentReceipt],
    mismatch: str,
) -> None:
    cache, path, receipt = receipts
    if mismatch == "identity":
        foreign = identity.model_copy(update={"capture": "a0" * 32})
        _write_receipt(path, receipt.model_copy(update={"identity": foreign}))
    elif mismatch == "alias":
        _alias_runtime(environment)
    elif mismatch == "inventory":
        (environment / "lib/settings").write_bytes(b"changed package")
    else:
        path.write_bytes(b"broken receipt")
    storage.CACHE_FILESYSTEM.seal(environment.resolve())

    assert storage._cached(cache, identity) is None
    assert path.exists()
    assert (environment / "pyvenv.cfg").read_bytes() == b"config fixture"
