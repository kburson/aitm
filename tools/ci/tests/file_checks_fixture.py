"""Provide exact Git index responses to a fresh file-check CLI process."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

_MAX_MANIFEST_BYTES = 64 * 1024


def reject_git(event, args):
    if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.spawn"}:
        executable = Path(os.fsdecode(args[0])).name
        if executable == "git" or executable.startswith("git-"):
            raise AssertionError(f"Unexpected Git launch during file checks: {event}")


def guard_processes():
    active = True

    def check(event, args):
        if active:
            reject_git(event, args)

    def finish():
        nonlocal active
        active = False

    sys.addaudithook(check)
    return finish


def run_cli(source, manifest, repo, tracked, tools, *argv):
    assert not manifest.is_relative_to(repo)
    payload = json.dumps(
        {
            "root": str(repo.resolve()),
            "tools": [str(tool.resolve()) for tool in tools],
            "tracked": [name.hex() for name in sorted(tracked)],
        },
        sort_keys=True,
    ).encode()
    assert len(payload) <= _MAX_MANIFEST_BYTES
    manifest.write_bytes(payload)
    return subprocess.run(
        [sys.executable, __file__, str(source), str(manifest), *map(str, argv)],
        capture_output=True,
        text=True,
        check=False,
    )


class FileCheckProcesses:
    def __init__(self, manifest):
        assert manifest.stat().st_size <= _MAX_MANIFEST_BYTES
        payload = json.loads(manifest.read_bytes())
        self.root = Path(payload["root"])
        self.linters = set(payload["tools"])
        self.tracked = tuple(bytes.fromhex(name) for name in payload["tracked"])
        self.native_run = subprocess.run

    def run(self, argv, **kwargs):
        if argv[0] != "git":
            assert str(argv[0]) in self.linters
            return self.native_run(argv, **kwargs)
        root = kwargs["cwd"]
        assert kwargs == {"cwd": root, "check": True, "stdout": subprocess.PIPE}
        assert root.is_relative_to(self.root)

        match tuple(argv[1:]):
            case ("rev-parse", "--is-inside-work-tree", "--show-prefix"):
                if not (self.root / ".git").is_dir():
                    raise subprocess.CalledProcessError(128, argv)
                relative = root.relative_to(self.root)
                prefix = b"" if root == self.root else os.fsencode(relative) + b"/"
                output = b"true\n" + prefix + b"\n"
            case ("ls-files", "-z", "--cached"):
                assert root == self.root and (self.root / ".git").is_dir()
                output = b"".join(name + b"\0" for name in self.tracked)
            case other:
                raise AssertionError(f"Unexpected file-check Git arguments: {other!r}")
        return subprocess.CompletedProcess(argv, 0, output, b"")


if __name__ == "__main__":
    sys.addaudithook(reject_git)
    source = Path(sys.argv.pop(1)).resolve(strict=True)
    manifest = Path(sys.argv.pop(1)).resolve(strict=True)
    assert source.name == "file_checks.py"
    sys.path.insert(0, str(source.parent))
    runner = FileCheckProcesses(manifest)
    with patch.object(subprocess, "run", runner.run):
        runpy.run_path(str(source), run_name="__main__")
