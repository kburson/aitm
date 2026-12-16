"""Independent sweep observations. Nothing here participates in story admission."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

REPO = "kburson/aitm"
REPO_ID = 1450406435
URL = f"https://github.com/{REPO}"
WORKFLOWS = {
    "category": (425235652, "category-full-sweep"),
    "native": (440519830, "native-platform-sweep"),
    "inventory": (440987598, "coverage-pages"),
    "wheel": (456678370, "core-wheel"),
    "shadow": (418826440, "scheduled-full-shadow"),
    "fast": (419184012, "fast-story-shadow"),
}
DAILY = {"category", "native", "inventory", "wheel"}
# The two new schedules first landed in #1213.
ACTIVATION = datetime(2026, 12, 16, 15, 6, 35, tzinfo=timezone.utc)
INVENTORY = "Collect pytest node IDs from the exact pull request tree"
WHEEL = "Run the common suites against the supplied wheel"
WINDOWS = "windows / Windows wheel and canonical bytes"
DARWIN_GIT = "darwin-git / observe"
# Each tuple requires successful jobs and, where indicated, their execution steps.
REQUIRED = {
    "category": {
        "Linux": {
            **{
                f"linux / {name}": "Run the assigned category"
                for name in ("fast-unit", "local-integration", "systems-integration")
            },
            "reconcile": "Verify exact assignment and outcomes",
        },
    },
    "native": {
        "macOS": {
            "macos / Darwin ACL, FSEvents and atomic rename": "Test native filesystem behavior"
        },
        "Windows": {WINDOWS: "Qualify native NTFS with the installed wheel"},
    },
    "diagnostic": {
        "macOS": {
            DARWIN_GIT: "Calibrate and measure the native linked checkout witness"
        }
    },
    "qualification": {
        "macOS": {
            DARWIN_GIT: "Complete required macOS file transport and hook witnesses"
        },
        "Windows": {WINDOWS: "Enforce the exact Windows NTFS witness budget"},
    },
    "inventory": {
        "Linux": {
            "Collect full test inventory (linux)": INVENTORY,
            **{
                f"Measure {name} coverage": None
                for name in ("core", "tooling", "usage")
            },
        },
        "macOS": {"Collect full test inventory (darwin)": INVENTORY},
        "Combined": {
            "Integration cap and #1045 coverage floor": "Enforce exact integration and per-file coverage thresholds"
        },
    },
    "wheel": {
        "Linux": {"Core installed wheel (linux)": WHEEL},
        "macOS": {"Core installed wheel (darwin)": WHEEL},
        "Combined": {
            "Core wheel qualification": "Verify the selected reports against the source and profile"
        },
    },
    "fast": {
        "macOS": {
            "bounded-fast-story-shadow": "Verify reviewed input and run bounded shadow"
        }
    },
    "shadow": {"macOS": {"full-suite-shadow": "Run full shadow scope"}},
}
TEST_STEPS = {
    step
    for hosts in REQUIRED.values()
    for jobs in hosts.values()
    for step in jobs.values()
    if step
} | {
    "Verify the installed command and exact output bytes",
    "Verify canonical installed wheel output",
    "Calibrate the owned process observer and measure the same NTFS contract",
    "Measure Core unit tests",
    "Measure CI, board and dashboard tooling tests",
    "Measure Core developer tooling and combine tooling coverage",
    "Measure the full Usage suite for the pull request",
}
FAILURE = re.compile(
    r"\bFAILED [^\r\n ]+\.py::|\b[1-9]\d* failed(?:,| in )|"
    r"Integration share exceeds 8%|(?:line|branch) coverage \d+/\d+|"
    r"collection drift\. Missing|has no measured coverage"
)


def route(run):
    if (
        run["event"] not in {"schedule", "workflow_dispatch"}
        or run["head_branch"] != "trunk"
        or run["repository"]["id"] != REPO_ID
        or run["head_repository"]["id"] != REPO_ID
        or not re.fullmatch("[a-f0-9]{40}", run["head_sha"])
    ):
        return None
    for key, (number, name) in WORKFLOWS.items():
        if (
            run["workflow_id"] == number
            and run["path"] == f".github/workflows/{name}.yml"
        ):
            return key
    return None


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@dataclass
class Observation:
    scope: str
    run: dict
    state: str
    passed: set[str]
    admission: str | None = None

    @property
    def link(self):
        return f"{URL}/actions/runs/{self.run['id']}/attempts/{self.run['run_attempt']}"

    @property
    def time(self):
        return timestamp(self.run["updated_at"])


def fast_admission(run, receipt):
    if not receipt or receipt.get("mode") != "selected":
        return None
    result = receipt.get("result") or {}
    selected = result.get("selected") or []
    revision = receipt.get("planning_commit", "")
    if (
        receipt.get("schema") == "aitm.ci-fast-story-shadow/v1"
        and receipt.get("repository_id") == REPO_ID
        and receipt.get("run_id") == run["id"]
        and receipt.get("attempt") == run["run_attempt"]
        and receipt.get("subject", {}).get("base") == run["head_sha"]
        and re.fullmatch("[0-9a-f]{40}", revision)
        and selected
        and sorted(selected) == result.get("mandatory")
        and result.get("outcomes") == dict.fromkeys(selected, "passed")
    ):
        return revision
    return None


def inspect(scope, run, jobs, logs, receipt=None):
    by_name = {job["name"]: job for job in jobs}
    if len(by_name) != len(jobs):
        raise ValueError("ambiguous sweep jobs")
    if (
        scope == "native"
        and run["event"] == "workflow_dispatch"
        and DARWIN_GIT in by_name
    ):
        scope = (
            "diagnostic"
            if by_name.get(WINDOWS, {}).get("conclusion") == "skipped"
            else "qualification"
        )

    def verified(name, step):
        job = by_name.get(name, {})
        return job.get("conclusion") == "success" and (
            not step
            or any(
                s["name"] == step and s["conclusion"] == "success" for s in job["steps"]
            )
        )

    required = REQUIRED[scope]
    passed = {
        host
        for host, needed in required.items()
        if all(verified(n, s) for n, s in needed.items())
    }
    if scope == "native" and not all(
        verified(WINDOWS, step)
        for step in (
            "Verify canonical installed wheel output",
            "Calibrate the owned process observer and measure the same NTFS contract",
        )
    ):
        passed.discard("Windows")
    if run["status"] != "completed":
        return Observation(scope, run, "pending", set())
    admission = None
    if scope == "fast" and passed:
        admission = fast_admission(run, receipt)
        if not admission:
            passed.clear()
            if receipt and receipt.get("mode") == "full-required":
                return Observation(scope, run, "full-required", passed)
    state = "investigate"
    if run["conclusion"] == "success" and passed == set(required):
        state = "pass"
    elif any(
        j["conclusion"] in {"cancelled", "timed_out", "failure"}
        and not j.get("runner_name")
        and not j.get("steps")
        for j in jobs
    ):
        state = "capacity"
    for job in jobs:
        if job["conclusion"] == "failure" and any(
            s["conclusion"] == "failure" and s["name"] in TEST_STEPS
            for s in job["steps"]
        ):
            text = logs(job["id"])
            if scope == "wheel":
                # The outer pytest case also fails for failed environment setup.
                text = re.sub(
                    r"FAILED [^\s]*test_wheel\.py::test_installed_matrix[^\n]*",
                    "",
                    text,
                )
                text = re.sub(r"\b[1-9]\d* failed(?:,| in )", "", text)
            if FAILURE.search(text):
                state = "defect"
                break
    return Observation(scope, run, state, passed, admission)


def retry(result):
    return (
        result.state == "capacity"
        and result.run["conclusion"] != "cancelled"
        and result.run["run_attempt"] < 3
    )


def stale(scope, last, now):
    return scope in DAILY and now - (last or ACTIVATION) >= timedelta(hours=24)


def last_pass(history):
    return max((o.time for o in history if o.state == "pass"), default=None)


def incident(history, now, scope=None):
    scope = scope or history[0].scope
    if stale(scope, last_pass(history), now):
        return "stale"
    return None


def merged(pr):
    return (
        pr["merged_at"]
        and pr["base"]["ref"] == "trunk"
        and re.fullmatch("[a-f0-9]{40}", pr["merge_commit_sha"])
    )


def repair_for(number, pulls, after):
    candidates = [
        p
        for p in pulls
        if merged(p)
        and timestamp(p["merged_at"]) > after
        and re.search(rf"(?im)^Repairs #{number}[ \t]*\r?$", p["body"] or "")
    ]
    return max(candidates, key=lambda p: p["merged_at"], default=None)


def repair_pass(items, pr, ancestor):
    # A retried run retains its original creation date. A later confirmed
    # failure invalidates an older pass even if listed after it by GitHub.
    for item in sorted(
        items, key=lambda o: (o.time, o.state == "defect"), reverse=True
    ):
        if item.state == "defect":
            return None
        if validates(item, pr, ancestor):
            return item
    return None


def validates(observation, pr, ancestor):
    if observation.scope == "fast":
        admission = re.search(r"(?im)^Admission ([a-f0-9]{40})\s*$", pr["body"] or "")
        if not admission or admission[1] != observation.admission:
            return False
    return (
        observation.state == "pass"
        and timestamp(observation.run["created_at"]) >= timestamp(pr["merged_at"])
        and ancestor(pr["merge_commit_sha"], observation.run["head_sha"])
    )


def attributed(story, pr, failed_sha, ancestor):
    return (
        "pull_request" not in story
        and story["state"] == "closed"
        and story["state_reason"] == "completed"
        and merged(pr)
        and re.search(
            rf"{re.escape(URL)}/pull/{pr['number']}(?!\d)", story["body"] or ""
        )
        and ancestor(pr["merge_commit_sha"], failed_sha)
    )
