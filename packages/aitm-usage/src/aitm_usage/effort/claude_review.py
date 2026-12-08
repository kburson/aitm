"""Preflight for the controlled, first-party Claude Code review comparison."""

import json
import sys
from pathlib import Path
from uuid import UUID

from ..types import _unique_fields
from .capture import (
    CaptureLimits,
    HarnessCommand,
    NativeProcessCapture,
    ProcessCapture,
    ProcessState,
)

OPUS_REVIEW_MODEL = "claude-opus-5-5"
CLAUDE_STANDARD_GLOBAL = "claude-api-standard-global"
_SETTINGS = ("--setting-sources", "")
# The native CLI uses USER to locate the existing macOS Keychain credential.
_REVIEW_ENV = frozenset({"USER"})
_PRINT = (
    *_SETTINGS,
    "-p",
    "--output-format",
    "stream-json",
    "--verbose",
    "--model",
    OPUS_REVIEW_MODEL,
    "--strict-mcp-config",
    "--mcp-config",
    '{"mcpServers":{}}',
    "--tools",
    "",
    "--session-id",
)
_AUTH_LIMITS = CaptureLimits(timeout_seconds=10, stdout_bytes=16 << 10)


def claude_review_command(
    executable: Path, cwd: Path, session: UUID, prompt: str
) -> HarnessCommand:
    """Build the re-playable shape that excludes caller settings and overrides."""
    return HarnessCommand(
        (str(executable), *_PRINT, str(session), "--", prompt), cwd, _REVIEW_ENV
    )


def is_controlled_review(command: HarnessCommand) -> bool:
    arguments = command.argv[1:]
    if (
        command.inherit_env != _REVIEW_ENV
        or len(arguments) != len(_PRINT) + 3
        or arguments[: len(_PRINT)] != _PRINT
        or arguments[-2] != "--"
    ):
        return False
    try:
        return str(UUID(arguments[-3])) == arguments[-3]
    except ValueError:
        return False


def _absent(filename: Path) -> bool:
    try:
        filename.lstat()
    except FileNotFoundError:
        return True
    return False


async def _controlled_settings(cwd: Path) -> bool:
    """Check the supported individual-account macOS environment before launch."""
    if sys.platform != "darwin":
        return False
    domain = "com.anthropic.claudecode.plist"
    preferences = Path("/Library/Managed Preferences")
    try:
        home = Path.home()
        for filename in (
            Path("/Library/Application Support/ClaudeCode/managed-settings.json"),
            Path("/Library/Application Support/ClaudeCode/managed-settings.d"),
            Path("/Library/Application Support/ClaudeCode/managed-mcp.json"),
            preferences / domain,
            preferences / home.name / domain,
            home / "Library/Managed Preferences" / domain,
        ):
            if not _absent(filename):
                return False
    except (OSError, RuntimeError):
        return False
    profiles = await NativeProcessCapture({"LC_ALL": "C"}).run(
        HarnessCommand(("/usr/bin/profiles", "status", "-type", "enrollment"), cwd),
        CaptureLimits(timeout_seconds=3, stdout_bytes=1024, stderr_bytes=1024),
    )
    return (
        profiles.process.state == ProcessState.EXITED
        and profiles.process.returncode == 0
        and not profiles.truncated_streams
        and profiles.stdout.splitlines()
        == [b"Enrolled via DEP: No", b"MDM enrollment: No"]
    )


async def first_party_review(command: HarnessCommand, runner: ProcessCapture) -> bool:
    if not await _controlled_settings(command.cwd):
        return False
    probe = HarnessCommand(
        (command.argv[0], *_SETTINGS, "auth", "status", "--json"),
        command.cwd,
        command.inherit_env,
    )
    result = await runner.run(probe, _AUTH_LIMITS)
    if (
        result.process.state != ProcessState.EXITED
        or result.process.returncode != 0
        or result.truncated_streams
        or len(result.stdout) > _AUTH_LIMITS.stdout_bytes
    ):
        return False
    try:
        status = json.loads(result.stdout, object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        return False
    # Organization-managed settings can take precedence over CLI setting sources.
    return (
        isinstance(status, dict)
        and status.get("loggedIn") is True
        and status.get("apiProvider") == "firstParty"
        and status.get("authMethod") == "claude.ai"
        and status.get("subscriptionType") in ("pro", "max")
    )
