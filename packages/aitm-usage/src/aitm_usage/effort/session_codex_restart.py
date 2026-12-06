"""Optional restart signal for the qualified macOS Codex Desktop build."""

import plistlib
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep, time
from uuid import UUID

from .session import SessionStore
from .session_watch import recover_composer
from .store import EffortError

_LAUNCH_LOG = re.compile(r"codex-desktop-([a-f0-9-]{36})-([0-9]+)-.*\.log")
_RESUME_FIELDS = re.compile(r"\b(conversationId|method|errorCode|hadPending)=([^\s]+)")
_WINDOW = 360
_DESKTOP_BUILD = "26.1201.41126"


def matching_resume(line: str, session: UUID, armed: float) -> bool:
    if "response_routed" not in line:
        return False
    pairs = _RESUME_FIELDS.findall(line)
    if len(pairs) != 4 or dict(pairs) != {
        "conversationId": str(session),
        "method": "thread/resume",
        "errorCode": "null",
        "hadPending": "true",
    }:
        return False
    try:
        moment = datetime.fromisoformat(line.split(maxsplit=1)[0])
        return moment.tzinfo is not None and moment.timestamp() >= armed
    except ValueError:
        return False


def _desktop_processes(executable: Path) -> set[int]:
    try:
        result = subprocess.run(
            ["ps", "-axo", "pid,comm"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise EffortError("Desktop restart process inspection timed out") from None
    if result.returncode:
        raise EffortError("Desktop restart process inspection failed")
    return {
        int(parts[0])
        for row in result.stdout.splitlines()[1:]
        if len(parts := row.lstrip().split(maxsplit=1)) == 2
        and parts[1] == str(executable)
    }


def _log_paths(root: Path):
    days = (datetime.now(), datetime.now(timezone.utc))
    directories = {root / day.strftime("%Y/%m/%d") for day in days}
    for directory in sorted(directories):
        for path in sorted(directory.glob("codex-desktop-*.log")):
            if path.is_symlink():
                continue
            matched = _LAUNCH_LOG.fullmatch(path.name)
            if matched:
                yield path, matched[1], int(matched[2])


def recover_after_desktop_restart(store: SessionStore, args) -> int:
    if sys.platform != "darwin":
        raise EffortError("This Desktop restart signal is qualified only on macOS")
    before = store.expected(args.session, args.attempt)
    if before.native is None:
        return 3
    executable = args.desktop_executable.resolve(strict=True)
    try:
        with (executable.parents[1] / "Info.plist").open("rb") as handle:
            bundle = plistlib.load(handle)
    except (OSError, ValueError, IndexError, plistlib.InvalidFileException):
        raise EffortError(
            "Could not verify the qualified Codex Desktop bundle"
        ) from None
    if not isinstance(bundle, dict) or (
        bundle.get("CFBundleIdentifier"),
        bundle.get("CFBundleShortVersionString"),
    ) != ("com.openai.codex", _DESKTOP_BUILD):
        raise EffortError("The Desktop restart signal is outside the qualified build")
    root = args.log_root.resolve(strict=True)
    baseline = _desktop_processes(executable)
    if len(baseline) != 1:
        raise EffortError("Expected one running qualified Codex Desktop process")
    armed = time()
    deadline = monotonic() + _WINDOW
    offsets: dict[Path, int] = {}
    absent = False
    resumed = False
    print("Codex Desktop restart observer ready", flush=True)
    while monotonic() < deadline:
        if resumed:
            result = recover_composer(store, args.session, args.attempt, args.codex)
            if result != 3:
                return result
            sleep(0.5)
            continue
        pids = _desktop_processes(executable)
        absent |= not pids
        if absent and len(pids) == 1 and pids != baseline:
            files = list(_log_paths(root))
            launch_ids = {launch for _, launch, pid in files if pid in pids}
            for path, launch, _ in files:
                if launch not in launch_ids:
                    continue
                with path.open(encoding="utf-8", errors="replace") as stream:
                    stream.seek(offsets.get(path, 0))
                    for _ in range(4000):
                        offset = stream.tell()
                        line = stream.readline()
                        if not line.endswith("\n"):
                            offsets[path] = offset
                            break
                        if matching_resume(line, args.session, armed):
                            resumed = True
                            break
                    else:
                        offsets[path] = stream.tell()
                if resumed:
                    break
        sleep(0.5)
    return 3
