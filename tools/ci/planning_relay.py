"""Send the fixed planning dependency relay from its hosted push context."""

import os
import shutil
import sys
from collections.abc import Mapping
from pathlib import Path

from github_transport import (
    PLANNING_RELAY_REF,
    PLANNING_RELAY_REPOSITORY,
    PLANNING_RELAY_REPOSITORY_ID,
    GhTransport,
    GitHubTransportError,
    Runner,
    run_bounded,
)

_PUSH_CONTEXT = {
    "GITHUB_ACTIONS": "true",
    "GITHUB_EVENT_NAME": "push",
    "GITHUB_REPOSITORY": PLANNING_RELAY_REPOSITORY,
    "GITHUB_REPOSITORY_ID": str(PLANNING_RELAY_REPOSITORY_ID),
    "GITHUB_REF": PLANNING_RELAY_REF,
    "GITHUB_SERVER_URL": "https://github.com",
}


def main(
    environment: Mapping[str, str] | None = None, *, runner: Runner = run_bounded
) -> int:
    environment = os.environ if environment is None else environment
    token = environment.get("GH_TOKEN")
    if not token or any(
        environment.get(key) != value for key, value in _PUSH_CONTEXT.items()
    ):
        print(
            "Planning relay unavailable: invalid hosted push context or token.",
            file=sys.stderr,
        )
        return 2
    executable = shutil.which("gh")
    if executable is None:
        print("Planning relay unavailable: GitHub CLI is unavailable.", file=sys.stderr)
        return 2
    try:
        github = GhTransport(
            Path(executable).absolute(),
            environment["GITHUB_REPOSITORY"],
            token,
            repository_id=PLANNING_RELAY_REPOSITORY_ID,
            runner=runner,
            timeout=30,
            max_bytes=65536,
        )
        github.dispatch_planning_relay(environment["GITHUB_REF"])
    except GitHubTransportError as error:
        print(f"Planning relay unavailable: {error.kind}.", file=sys.stderr)
        return 2
    except ValueError:
        print(
            "Planning relay unavailable: invalid transport configuration.",
            file=sys.stderr,
        )
        return 2
    print("Planning relay dispatch accepted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
