"""Real Git discovery and chaining through the generated Core hook."""

import json
import os
import shutil
import subprocess
import sys
import zlib
from collections import Counter
from hashlib import sha1
from pathlib import Path

from aitm_core.setup.hooks import _backup, _wrapper

BRANCH = "refs/heads/trunk"


def _git_directory(path: Path, config: str) -> None:
    (path / "objects").mkdir(parents=True)
    (path / "refs/heads").mkdir(parents=True)
    (path / "HEAD").write_text(f"ref: {BRANCH}\n", encoding="ascii")
    (path / "config").write_text(config, encoding="utf-8")


def _object(git_directory: Path, kind: bytes, body: bytes) -> str:
    content = kind + b" " + str(len(body)).encode() + b"\0" + body
    oid = sha1(content).hexdigest()
    path = git_directory / "objects" / oid[:2] / oid[2:]
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(zlib.compress(content))
    return oid


def test_hook_chain(tmp_path):
    root = tmp_path.resolve()
    checkout = root / "checkout"
    receiver = root / "receiver.git"
    git_directory = checkout / ".git"
    _git_directory(receiver, "[core]\nrepositoryformatversion = 0\nbare = true\n")
    _git_directory(
        git_directory,
        '[core]\nrepositoryformatversion = 0\nbare = false\nhooksPath = "custom hooks"\n'
        f'[remote "origin"]\nurl = "{receiver}"\n',
    )
    tree = _object(git_directory, b"tree", b"")
    author = b"Hook Fixture <fixture@example.invalid> 1795622400 +0000"
    commit = _object(
        git_directory,
        b"commit",
        b"tree "
        + tree.encode()
        + b"\nauthor "
        + author
        + b"\ncommitter "
        + author
        + b"\n\nHook fixture\n",
    )
    (git_directory / BRANCH).write_text(commit + "\n", encoding="ascii")

    wrapper = checkout / "custom hooks" / "pre-push"
    wrapper.parent.mkdir()
    wrapper.write_bytes(_wrapper("pre-push"))
    wrapper.chmod(0o755)
    original = _backup(wrapper)
    # Deliberately omit a shebang. The native runner must retry ENOEXEC via sh.
    original.write_bytes(
        b'printf "%s\\000" "$@" > "$AITM_TEST_ARGV"\n'
        b'while IFS= read -r update; do printf "%s\\n" "$update"; done > "$AITM_TEST_STDIN"\n'
        b'printf "%s\\000%s\\000" "$PWD" "$AITM_TEST_SENTINEL" > "$AITM_TEST_CONTEXT"\n'
        b"exit 17\n"
    )
    original.chmod(0o755)

    git = shutil.which("git")
    assert git is not None
    executable = Path(git).absolute()
    if sys.platform == "darwin" and executable == Path("/usr/bin/git"):
        # Use the selected developer tool directly, without the /usr/bin shim.
        selected = subprocess.check_output(
            ("/usr/bin/xcrun", "--find", "git"), timeout=10
        )
        executable = Path(os.fsdecode(selected.removesuffix(b"\n")))
        assert executable.is_absolute() and executable != Path("/usr/bin/git")
    trace = root / "git-trace.jsonl"
    arguments = root / "argv.bin"
    stdin = root / "stdin.bin"
    context = root / "context.bin"
    env = {
        "HOME": str(root),
        "PATH": os.pathsep.join((str(executable.parent), os.defpath)),
        "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_TRACE2_EVENT": str(trace),
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "AITM_TEST_ARGV": str(arguments),
        "AITM_TEST_STDIN": str(stdin),
        "AITM_TEST_CONTEXT": str(context),
        "AITM_TEST_SENTINEL": "original hook environment",
    }
    assert not trace.exists()
    result = subprocess.run(
        [str(executable), "push", "--dry-run", "origin", f"{BRANCH}:{BRANCH}"],
        cwd=checkout,
        env=env,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode != 0
    assert arguments.is_file(), result.stderr.decode(errors="replace")
    assert arguments.read_bytes() == b"origin\0" + os.fsencode(receiver) + b"\0"
    assert stdin.read_bytes() == f"{BRANCH} {commit} {BRANCH} {'0' * 40}\n".encode()
    assert (
        context.read_bytes() == os.fsencode(checkout) + b"\0original hook environment\0"
    )
    assert not (receiver / BRANCH).exists()

    events = [json.loads(line) for line in trace.read_bytes().splitlines()]
    children = [row for row in events if row["event"] == "child_start"]
    assert Counter(row.get("child_class") for row in children) == {
        "transport/file": 1,
        "hook": 1,
    }
    (launched,) = [row for row in children if row["child_class"] == "hook"]
    assert Path(launched["argv"][0]).name == "pre-push"
    assert (checkout / launched["argv"][0]).resolve() == wrapper.resolve()
    (exit_event,) = [
        row
        for row in events
        if row["event"] == "child_exit"
        and row["sid"] == launched["sid"]
        and row["child_id"] == launched["child_id"]
    ]
    assert exit_event["code"] == 17

    starts = [row for row in events if row["event"] == "start"]
    assert starts[0]["argv"][0] == str(executable)
    assert len(starts) == 5
    assert Counter(row["name"] for row in events if row["event"] == "cmd_name") == {
        "push": 1,
        "receive-pack": 1,
        "check-ref-format": 1,
        "rev-parse": 2,
    }
    assert {row["sid"] for row in starts} == {
        row["sid"] for row in events if row["event"] == "exit"
    }
    versions = {row["exe"] for row in events if row["event"] == "version"}
    assert len(versions) == 1
    print(
        f"Core Git hook ({executable}, Git {versions.pop()}): {len(starts)} Git starts including receive-pack, zero fixture Git starts"
    )
