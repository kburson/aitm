"""Fetch and resolve the exact planning ref used by the dashboard Make target."""

import argparse
import subprocess
import sys


class DashboardPlanningGit:
    def fetch(self) -> int:
        return self._run(
            "fetch", "origin", "refs/heads/planning:refs/remotes/origin/planning"
        )

    def resolve(self) -> int:
        return self._run("rev-parse", "--verify", "refs/remotes/origin/planning")

    def _run(self, *arguments: str) -> int:
        """Keep native Git's working directory, streams and shell exit status."""
        try:
            result = subprocess.run(["git", *arguments], check=False)
        except FileNotFoundError:
            print("git: command not found", file=sys.stderr)
            return 127
        except OSError as error:
            print(f"git: {error.strerror}", file=sys.stderr)
            return 126
        code = result.returncode
        return 128 - code if code < 0 else code


def main(
    argv: list[str] | None = None, *, git: DashboardPlanningGit | None = None
) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("fetch", "resolve"))
    args = parser.parse_args(argv)
    selected = DashboardPlanningGit() if git is None else git
    return selected.fetch() if args.operation == "fetch" else selected.resolve()


if __name__ == "__main__":
    raise SystemExit(main())
