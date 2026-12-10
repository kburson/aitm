"""Drop one acknowledged planning publication in a disposable Git fixture."""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import mkdtemp

_SETTINGS = "AITM_C101_PLANNING_FAULT"


@dataclass(frozen=True, slots=True)
class PlanningAckFault:
    env: dict[str, str]
    directory: Path

    def disarm(self) -> None:
        (self.directory / "armed").unlink(missing_ok=True)

    def events(self) -> tuple[dict, ...]:
        trace = self.directory / "transport.jsonl"
        if not trace.exists():
            return ()
        return tuple(json.loads(line) for line in trace.read_bytes().splitlines())


def planning_ack_fault(
    tmp_path: Path, cwd: Path, remote: Path, ref: str, env: dict[str, str]
) -> PlanningAckFault:
    """Insulate the fault to one checkout's exact disposable bare planning ref."""
    candidate = shutil.which("git", path=env.get("PATH"))
    if candidate is None:
        raise ValueError("The installed fixture requires native Git.")
    real = Path(candidate).resolve(strict=True)
    checkout = cwd.resolve(strict=True)
    bare = remote.resolve(strict=True)
    if not ref.startswith("refs/heads/"):
        raise ValueError("Expected the literal planning branch ref.")
    subprocess.run(
        (real, "check-ref-format", ref), env=env, capture_output=True, check=True
    )
    info = subprocess.run(
        (real, "-C", bare, "rev-parse", "--is-bare-repository"),
        env=env,
        capture_output=True,
        check=True,
    )
    if info.stdout.strip() != b"true":
        raise ValueError("Expected an isolated bare planning repository.")
    directory = Path(mkdtemp(prefix="c101-planning-fault-", dir=tmp_path)).resolve()
    settings = directory / "settings.json"
    settings.write_text(
        json.dumps(
            {
                "git": str(real),
                "cwd": str(checkout),
                "remote": str(bare),
                "ref": ref,
            }
        )
    )
    (directory / "armed").touch()
    shim = directory / "git"
    shim.write_text(
        "#!/bin/sh\nexec "
        + shlex.join((sys.executable, "-I", str(Path(__file__).resolve())))
        + ' "$@"\n'
    )
    shim.chmod(0o700)
    return PlanningAckFault(
        {
            **env,
            "PATH": str(directory) + os.pathsep + env.get("PATH", os.defpath),
            "GIT_ALLOW_PROTOCOL": "file",
            _SETTINGS: str(settings),
        },
        directory,
    )


def _endpoint_matches(argument: str, remote: str) -> bool:
    endpoint = Path(argument)
    return endpoint.is_absolute() and endpoint.resolve() == Path(remote)


def _planning_command(argv, settings):
    if (
        len(argv) < 4
        or argv[0] != "-C"
        or Path(argv[1]).resolve() != Path(settings["cwd"])
    ):
        return None
    args = argv[2:]
    ref = settings["ref"]
    remote = settings["remote"]
    if (
        len(args) == 6
        and args[:2] == ["push", "--porcelain"]
        and args[2].startswith(f"--force-with-lease={ref}:")
        and args[3] == "--"
        and _endpoint_matches(args[4], remote)
        and args[5].endswith(f":{ref}")
        and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", args[5].split(":")[0])
    ):
        return "receive-pack"
    if (
        len(args) == 6
        and args[:4] == ["ls-remote", "--refs", "--exit-code", "--"]
        and _endpoint_matches(args[4], remote)
        and args[5] == ref
    ):
        return "advertisement"
    if (
        len(args) > 3
        and "fetch" in args[:-3]
        and args[-3] == "--"
        and _endpoint_matches(args[-2], remote)
        and args[-1].startswith(f"+{ref}:refs/aitm/candidates/planning-")
    ):
        return "fetch"
    return None


def _forward(result):
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    return result.returncode


def _dropped(message):
    sys.stderr.write(f"fixture transport {message}\n")
    return 69


def _git_shim():
    import fcntl

    settings_path = Path(os.environ[_SETTINGS])
    settings = json.loads(settings_path.read_bytes())
    directory = settings_path.parent
    real, remote, ref = (settings[key] for key in ("git", "remote", "ref"))
    argv = sys.argv[1:]
    kind = _planning_command(argv, settings)
    if kind is None:
        os.execv(real, [real, *argv])

    def trace(**entry):
        with (directory / "transport.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps(entry) + "\n")

    def tip():
        return subprocess.check_output(
            (real, "-C", remote, "rev-parse", "--verify", ref), text=True
        ).strip()

    with (directory / "transport.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        armed = (directory / "armed").exists()
        received = directory / "received-tip"
        if kind == "receive-pack":
            before = tip()
            if armed and received.exists():
                trace(kind=kind, before=before, after=before, status=69, dropped=False)
                return _dropped("held a second planning push during the interruption")
            result = subprocess.run((real, *argv), capture_output=True, check=False)
            after = tip()
            lease = argv[-4].rsplit(":", 1)[-1]
            proposed = argv[-1].split(":", 1)[0]
            dropped = (
                armed
                and result.returncode == 0
                and before == lease
                and (after == proposed != before)
            )
            if dropped:
                received.write_text(after)
            trace(
                kind=kind,
                before=before,
                after=after,
                status=result.returncode,
                dropped=dropped,
            )
            if dropped:
                return _dropped("dropped the acknowledged planning publication")
        elif armed and received.exists():
            trace(kind=f"masked-{kind}")
            return _dropped(f"hidden the selected planning {kind}")
        else:
            result = subprocess.run((real, *argv), capture_output=True, check=False)
            entry = (
                {"result": result.stdout.decode()} if kind == "advertisement" else {}
            )
            trace(kind=kind, status=result.returncode, **entry)
        return _forward(result)


if __name__ == "__main__":
    raise SystemExit(_git_shim())
