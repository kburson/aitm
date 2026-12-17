"""Materialize the shared logical cases upstream of the pinned D1 reader."""

import hashlib
import json
from pathlib import Path

from dashboard_git_fixture import DashboardGit

from tools.story_dashboard.dependency_source import (
    PRIVATE,
    TrustedApproval,
    load_dependency_profile,
    read_dependency_snapshot,
)

CASES = Path(__file__).parent / "fixtures" / "dependency-maps"


def read_case(path):
    case = json.loads(path.read_bytes())
    if case["schema"] != "aitm.dependency-map-fixture/v1":
        raise ValueError("unsupported dependency fixture")
    return case


def pin_case(git: DashboardGit, root: Path, case):
    """Return checkout, commit and trusted fixture approval for downstream tests."""
    repo = git.checkout(root)
    scan = case["scan_input"]
    for record in case["records"]:
        number = record["id"]
        if number in scan["incoming_unresolved"]:
            # Preserve declarations referencing this unavailable prerequisite.
            continue
        fields = record.copy()
        if number in scan["outgoing_incomplete"]:
            # An unreadable item in the dependent's list leaves a scan gap.
            fields["blocked-by"] = [*fields["blocked-by"], None]
        folder = repo / ".aitm/stories" / f"{number // 100:03d}" / str(number)
        folder.mkdir(parents=True)
        header = "".join(f"{k}: {json.dumps(v)}\n" for k, v in fields.items())
        (folder / "story.md").write_text(f"---\n{header}---\n", encoding="utf-8")

    profile = case["profile"]
    key = profile["key"]
    if key == PRIVATE:
        return repo, git.commit(repo), None

    path = repo / ".aitm/visibility/dependency-map-profiles" / f"{key}.json"
    path.parent.mkdir(parents=True)
    raw = json.dumps(profile, sort_keys=True).encode()
    path.write_bytes(raw)
    commit = git.commit(repo)
    approval = TrustedApproval(
        repo, commit, "review-1", hashlib.sha256(raw).hexdigest()
    )
    return repo, commit, approval


def admit_case(git, root, case):
    repo, commit, approval = pin_case(git, root, case)
    policy = case["profile"]
    profile = load_dependency_profile(
        repo, commit, policy["key"], policy["destination"], approval=approval
    )
    return read_dependency_snapshot(repo, commit, profile)
