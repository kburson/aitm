"""Exercise the dashboard planning checkout separately from the G08 witness."""

import json
import os
import subprocess
import sys
from hashlib import sha1
from pathlib import Path
from shutil import copytree, which
from unittest.mock import Mock, call
from zlib import compress

import pytest


def _seed_commit(
    root: Path, branch: str, message: str, *, parent: str | None = None
) -> str:
    metadata = root / ".git"
    objects = metadata / "objects"
    objects.mkdir(parents=True)
    refs = metadata / "refs/heads"
    refs.mkdir(parents=True)
    (metadata / "HEAD").write_text(f"ref: refs/heads/{branch}\n")
    (metadata / "config").write_bytes(
        b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    )

    def seed(kind: str, body: bytes) -> str:
        content = f"{kind} {len(body)}\0".encode("ascii") + body
        oid = sha1(content).hexdigest()
        folder = objects / oid[:2]
        folder.mkdir(exist_ok=True)
        (folder / oid[2:]).write_bytes(compress(content))
        return oid

    tree = seed("tree", b"")
    actor = "Fixture <fixture@example.invalid> 1700000000 +0000"
    parents = f"parent {parent}\n" if parent is not None else ""
    body = f"tree {tree}\n{parents}author {actor}\ncommitter {actor}\n\n{message}\n"
    commit = seed("commit", body.encode("ascii"))
    (refs / branch).write_text(f"{commit}\n")
    return commit


def test_dashboard_planning_cli_uses_selected_operation(monkeypatch, capsys):
    from tools.story_dashboard import planning_checkout

    launch = Mock(side_effect=[Mock(returncode=47), Mock(returncode=0)])
    monkeypatch.setattr(planning_checkout.subprocess, "run", launch)
    assert planning_checkout.main(["fetch"]) == 47
    assert planning_checkout.main(["resolve"]) == 0
    assert launch.call_args_list == [
        call(
            [
                "git",
                "fetch",
                "origin",
                "refs/heads/planning:refs/remotes/origin/planning",
            ],
            check=False,
        ),
        call(
            ["git", "rev-parse", "--verify", "refs/remotes/origin/planning"],
            check=False,
        ),
    ]
    assert capsys.readouterr() == ("", "")

    selected = Mock()
    selected.fetch.return_value = 3
    selected.resolve.return_value = 90
    assert planning_checkout.main(["fetch"], git=selected) == 3
    assert planning_checkout.main(["resolve"], git=selected) == 90
    assert selected.mock_calls == [call.fetch(), call.resolve()]

    launch.side_effect = [
        FileNotFoundError(),
        PermissionError(13, "Permission denied"),
        Mock(returncode=-15),
    ]
    assert planning_checkout.main(["fetch"]) == 127
    assert planning_checkout.main(["resolve"]) == 126
    assert planning_checkout.main(["fetch"]) == 143
    assert capsys.readouterr().err == "git: command not found\ngit: Permission denied\n"


def test_dashboard_planning_git_updates_tracking_ref_offline(
    tmp_path, monkeypatch, capfd
):
    from tools.story_dashboard import planning_checkout

    upstream = tmp_path / "file remote"
    caller = tmp_path / "checkout"
    old = _seed_commit(caller, "trunk", "old fixture")
    current = _seed_commit(upstream, "planning", "fresh fixture", parent=old)
    copytree(caller / ".git/objects", upstream / ".git/objects", dirs_exist_ok=True)
    tracking = caller / ".git/refs/remotes/origin/planning"
    tracking.parent.mkdir(parents=True)
    tracking.write_text(old + "\n")
    with (caller / ".git/config").open("a", encoding="utf-8") as config:
        config.write(
            f'[remote "origin"]\nurl = {upstream.as_uri()}\n[maintenance]\nauto = false\n'
        )
    monkeypatch.chdir(caller)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    for name in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_CONFIG_COUNT",
        "GIT_CONFIG_PARAMETERS",
    ):
        monkeypatch.delenv(name, raising=False)

    source = Path(__file__).resolve().parents[3]
    fetch = subprocess.run(
        [sys.executable, "-m", "tools.story_dashboard.planning_checkout", "fetch"],
        env=os.environ | {"PYTHONPATH": str(source)},
        text=True,
        capture_output=True,
        check=False,
    )
    assert fetch.returncode == 0, fetch.stderr
    assert "origin/planning" in fetch.stderr
    assert tracking.read_text() == current + "\n"
    assert (
        (caller / ".git/FETCH_HEAD").read_bytes().startswith(current.encode() + b"\t")
    )
    assert (caller / ".git/refs/heads/trunk").read_text() == old + "\n"
    assert planning_checkout.main(["resolve"]) == 0
    assert capfd.readouterr() == (current + "\n", "")
    tracking.unlink()
    assert planning_checkout.main(["resolve"]) == 128
    assert capfd.readouterr().err.startswith("fatal:")


def test_dashboard_make_keeps_fetch_output_and_stops_before_snapshot_on_failure(
    tmp_path,
):
    make = which("make")
    if make is None:
        pytest.skip("requires make")
    repo = Path(__file__).resolve().parents[3]
    scripts = tmp_path / "bin"
    scripts.mkdir()
    trace = tmp_path / "calls.jsonl"
    helper = scripts / "fixture-python"
    helper.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        "from pathlib import Path\n"
        "args = sys.argv[1:]\n"
        "with open(os.environ['DASHBOARD_TRACE'], 'a') as trace:"
        " trace.write(json.dumps([Path(sys.argv[0]).name, *args]) + '\\n')\n"
        "if args[-2:] == ['tools.story_dashboard.planning_checkout', 'fetch']:\n"
        "    print('fetch output')\n"
        "    raise SystemExit(int(os.getenv('DASHBOARD_FETCH_STATUS', '0')))\n"
        "if args[-2:] == ['tools.story_dashboard.planning_checkout', 'resolve']:\n"
        "    print('c' * 40)\n"
        "    raise SystemExit(int(os.getenv('DASHBOARD_RESOLVE_STATUS', '0')))\n"
    )
    helper.chmod(0o700)
    (scripts / "open").symlink_to(helper)
    git = scripts / "git"
    git.write_text("#!/bin/sh\nexit 99\n")
    git.chmod(0o700)
    environment = {
        "PATH": str(scripts) + os.pathsep + os.defpath,
        "PYTHON_BIN": str(helper),
        "TMPDIR": str(tmp_path),
        "DASHBOARD_TRACE": str(trace),
    }
    command = [make, "-f", str(repo / "Makefile"), "dashboard"]
    succeeded = subprocess.run(
        command, cwd=tmp_path, env=environment, capture_output=True, text=True
    )
    assert succeeded.returncode == 0, succeeded.stderr
    assert "fetch output" in succeeded.stdout
    commands = [json.loads(line) for line in trace.read_text().splitlines()]
    assert commands[0][1:] == ["-m", "tools.board_sync.local_sync", "open"]
    snapshot = next(
        args for args in commands if "tools.story_dashboard.snapshot" in args
    )
    render = next(args for args in commands if "tools.story_dashboard.render" in args)
    output = Path(snapshot[snapshot.index("--output") + 1])
    assert snapshot[snapshot.index("--repo") + 1] == str(tmp_path)
    assert snapshot[snapshot.index("--commit") + 1] == "c" * 40
    assert render[3:] == [
        "--snapshot",
        str(output / "snapshot.json"),
        "--output",
        str(output / "dashboard.html"),
    ]
    assert commands[-1] == ["open", str(output / "dashboard.html")]

    for operation, code, count in (("fetch", 47, 3), ("resolve", 48, 4)):
        trace.unlink()
        failed = subprocess.run(
            command,
            cwd=tmp_path,
            env=environment | {f"DASHBOARD_{operation.upper()}_STATUS": str(code)},
            capture_output=True,
            text=True,
        )
        assert failed.returncode != 0
        assert str(code) in failed.stderr
        commands = [json.loads(line) for line in trace.read_text().splitlines()]
        assert commands[-1][1:] == [
            "-m",
            "tools.story_dashboard.planning_checkout",
            operation,
        ]
        assert len(commands) == count


if sys.platform != "linux":
    # Category collection must match the platform's exact catalog entries.
    test_dashboard_planning_git_updates_tracking_ref_offline.__test__ = False
    test_dashboard_make_keeps_fetch_output_and_stops_before_snapshot_on_failure.__test__ = False


def test_dashboard_module_entrypoint_returns_selected_git_status(monkeypatch):
    import runpy

    from tools.story_dashboard import planning_checkout

    run_git = Mock(return_value=Mock(returncode=47))
    monkeypatch.setattr(sys, "argv", ["planning_checkout", "resolve"])
    monkeypatch.setattr(subprocess, "run", run_git)
    with pytest.warns(RuntimeWarning, match="found in sys.modules"):
        with pytest.raises(SystemExit) as failure:
            runpy.run_module(planning_checkout.__name__, run_name="__main__")
    assert failure.value.code == 47
    run_git.assert_called_once_with(
        ["git", "rev-parse", "--verify", "refs/remotes/origin/planning"], check=False
    )
