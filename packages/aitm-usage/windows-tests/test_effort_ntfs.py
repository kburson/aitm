"""Native NTFS contract for the installed portable effort command."""

import ctypes
import json
import os
import platform
import subprocess
import sys
from ctypes import wintypes
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from uuid import UUID

import pytest
from dulwich.index import commit_tree
from dulwich.objects import Blob, Commit
from dulwich.repo import Repo

from aitm_usage.effort.filesystem import (
    PortableEffortFilesystem,
    select_effort_filesystem,
)
from aitm_usage.effort.pinned_report import canonical, report_path, validate_envelope
from aitm_usage.host_fs import HostFilesystemError, private_filesystem
from aitm_usage.host_watch import WatchError, WatchSet


def _ntfs_root(path: Path) -> Path:
    assert sys.platform == "win32", "Windows wheel qualification requires Windows"
    root = path.resolve(strict=True)
    library = ctypes.WinDLL("kernel32", use_last_error=True)
    volume = ctypes.create_unicode_buffer(32768)
    name = ctypes.create_unicode_buffer(32)
    get_path = library.GetVolumePathNameW
    get_path.argtypes = (wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD)
    get_path.restype = wintypes.BOOL
    get_info = library.GetVolumeInformationW
    get_info.argtypes = (
        wintypes.LPCWSTR,
        wintypes.LPWSTR,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPWSTR,
        wintypes.DWORD,
    )
    get_info.restype = wintypes.BOOL
    assert get_path(str(root), volume, len(volume)), ctypes.get_last_error()
    assert get_info(volume.value, None, 0, None, None, None, name, len(name)), (
        ctypes.get_last_error()
    )
    assert name.value == "NTFS", f"expected NTFS, observed {name.value}"
    print(f"{platform.platform()}, Python {platform.python_version()}, {name.value}")
    return root


def test_ntfs_reads_exact_inputs_and_refuses_native_custody(tmp_path):
    root = _ntfs_root(tmp_path)
    inputs = root / "EffortFiles"
    inputs.mkdir()
    exact = inputs / "RateCard.json"
    body = b"prefix\r\n\x00\xff\n"
    exact.write_bytes(body)
    filesystem = select_effort_filesystem()
    assert filesystem.read_bounded(exact, len(body) + 1) == body
    assert filesystem.read_bounded(exact, 6) == b"prefix"

    legacy_filesystem = PortableEffortFilesystem()
    assert legacy_filesystem.load_bytes(exact) == body
    missing = inputs / "usage.jsonl"
    with pytest.raises(FileNotFoundError) as error:
        legacy_filesystem.load_bytes(missing)
    assert error.value.filename == str(missing)

    aliases = (inputs / "ratecard.json", root / "effortfiles" / exact.name)
    for alias in aliases:
        assert alias.is_file(), (
            "qualification requires the case-insensitive NTFS lookup"
        )
        with pytest.raises(OSError, match="exact Windows"):
            filesystem.read_bounded(alias, len(body) + 1)
    with pytest.raises(OSError, match="canonical"):
        filesystem.read_bounded(inputs / "RateCard.json:stream", len(body) + 1)

    junction = root / "junction"
    subprocess.run(
        [os.environ["COMSPEC"], "/d", "/c", "mklink", "/J", str(junction), str(inputs)],
        check=True,
        capture_output=True,
        timeout=10,
    )
    assert junction.is_junction() and (junction / exact.name).is_file()
    with pytest.raises(OSError, match="exact Windows"):
        filesystem.read_bounded(junction / exact.name, len(body) + 1)
    with pytest.raises(HostFilesystemError, match="unavailable"):
        private_filesystem.check_acl(exact)
    with pytest.raises(HostFilesystemError, match="unavailable"):
        private_filesystem.open_read(exact)
    with pytest.raises(WatchError, match="unsupported"):
        WatchSet(())


def _seed_commit(repository: Repo, files: dict[str, bytes], parent=None) -> str:
    store = repository.object_store
    files_for_tree = []
    for name, data in files.items():
        blob = Blob.from_string(data)
        store.add_object(blob)
        files_for_tree.append((name.encode("ascii"), blob.id, 0o100644))
    commit = Commit()
    commit.tree = commit_tree(store, files_for_tree)
    commit.parents = [parent.encode("ascii")] if parent else []
    commit.author = commit.committer = b"Effort Fixture <fixture@example.invalid>"
    commit.author_time = commit.commit_time = 1795622400
    commit.author_timezone = commit.commit_timezone = 0
    commit.message = b"Seed pinned effort fixture\n"
    store.add_object(commit)
    repository.refs[b"refs/heads/planning"] = commit.id
    return commit.id.decode("ascii")


def test_ntfs_installed_report_writes_exact_redirected_bytes(tmp_path):
    root = _ntfs_root(tmp_path)
    checkout = root / "planning"
    cli = Path(sys.executable).with_name("aitm-effort.exe")
    assert cli.is_file() and cli.is_relative_to(Path(sys.prefix))
    env = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_")
    }
    home = root / "git-home"
    home.mkdir()
    trace = root / "git-trace.jsonl"
    (home / ".gitconfig").write_bytes(
        f'[trace2]\neventTarget = "{trace.as_posix()}"\n'.encode()
    )
    env.update(HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home))
    rate = files("aitm_usage").joinpath("rates/effort/2026-11-25-sol-standard.json")
    assert Path(str(rate)).is_relative_to(Path(sys.prefix)), (
        "rate card must come from the wheel"
    )
    card = root / "RateCard.json"
    card.write_bytes(rate.read_bytes())

    def redirect(output: Path, *arguments: str) -> bytes:
        with output.open("wb") as stream:
            result = subprocess.run(
                [str(cli), "--project", str(UUID(int=451)), *arguments],
                stdout=stream,
                stderr=subprocess.PIPE,
                cwd=root,
                env=env,
                timeout=30,
            )
        assert result.returncode == 0, result.stderr.decode(errors="replace")
        raw = output.read_bytes()
        assert raw.endswith(b"\n") and b"\r" not in raw
        return raw

    repo = Repo.init_bare(checkout, mkdir=True, default_branch=b"planning")
    story = {".aitm/stories/004/458/story.md": b"---\nid: 458\n---\n"}
    pin = _seed_commit(repo, story)
    assert not trace.exists()
    frozen = redirect(
        root / "report.json",
        "story-report-build",
        "458",
        "--repository",
        str(checkout),
        "--planning-commit",
        pin,
        "--window-start",
        "2026-11-25T00:00:00Z",
        "--window-end",
        "2026-11-26T00:00:00Z",
        "--cutoff",
        "2026-11-26T01:00:00Z",
        "--rate-card",
        str(card),
        "--rate-sha256",
        sha256(card.read_bytes()).hexdigest(),
    )
    report = validate_envelope(frozen)
    assert frozen == canonical(report)
    report_id = report["report_id"]
    path = report_path(458, report_id)
    sealed = _seed_commit(repo, story | {path: frozen}, parent=pin)
    repo.close()
    view = redirect(
        root / "report.txt",
        "story-report-open",
        "458",
        report_id,
        "--repository",
        str(checkout),
        "--artifact-commit",
        sealed,
        "--format",
        "text",
    )
    assert view == report["text"].encode("ascii")
    events = [json.loads(line) for line in trace.read_bytes().splitlines()]
    starts = [event["argv"][3] for event in events if event["event"] == "start"]
    assert len(starts) < 10, f"Git started {len(starts)} times: {starts!r}"
    assert set(starts) == {"rev-parse", "ls-tree", "cat-file"}
    assert not any(event["event"] == "child_start" for event in events)
    versions = {event["exe"] for event in events if event["event"] == "version"}
    assert len(versions) == 1
    print(f"Git {versions.pop()}; {len(starts)} adapter starts, zero Git descendants")
