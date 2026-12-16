"""Reconcile independent trunk sweeps into owner-assigned issues and a #418 comment."""

import argparse
import json
import os
import re
import shutil
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from urllib.parse import urlencode
from zipfile import BadZipFile, ZipFile

from tools.ci import deferred_sweeps as policy
from tools.ci.github_transport import GitHubTransportError, run_bounded

BOT = 41898282
OWNER = 1082467
MARKER = "<!-- aitm-deferred-v1"
BOARD = f"{MARKER} dashboard -->"
LOOKBACK = timedelta(days=7)


class GitHub:
    def __init__(self, publish):
        self.publish = publish

    def request(self, method, path, body=None):
        command = (
            shutil.which("gh") or "gh",
            "api",
            "--method",
            method,
            f"repos/{policy.REPO}/{path}",
        )
        # Raw output stays in bounded memory, never in the terminal or comment.
        if path.endswith(("/logs", "/zip")):
            command += ("--allow-escape-sequences",)
        if body is not None:
            command += ("--input", "-")
        output = run_bounded(
            command,
            body=body,
            credentials=os.environ,
            timeout=40,
            limit=16 * 1024 * 1024,
        )
        if output.returncode:
            raise RuntimeError(f"GitHub {method} failed for {path}")
        return output.stdout

    def get(self, path):
        return json.loads(self.request("GET", path))

    def pages(self, path, field=None):
        sep = "&" if "?" in path else "?"
        for page in range(1, 21):
            doc = self.get(f"{path}{sep}per_page=100&page={page}")
            rows = doc[field] if field else doc
            yield from rows
            if len(rows) < 100:
                return
        raise RuntimeError("incomplete GitHub history")

    def write(self, method, path, **data):
        print(method, path)
        if not self.publish:
            if path == "issues":
                return dict(data, number=0, state="open", user={"id": BOT})
            return None
        result = self.request(method, path, json.dumps(data).encode() if data else None)
        return json.loads(result) if result else None

    def logs(self, job):
        try:
            return self.request("GET", f"actions/jobs/{job}/logs").decode(
                errors="replace"
            )
        except (RuntimeError, GitHubTransportError):
            print(f"Cannot confirm test output for job {job}")
            return ""

    def fast_receipt(self, attempt):
        name = f"aitm-fast-shadow-a{attempt['run_attempt']}"
        route = f"actions/runs/{attempt['id']}/artifacts?name={name}"
        rows = [
            r
            for r in self.pages(route, "artifacts")
            if not r["expired"] and r["name"] == name
        ]
        if len(rows) != 1:
            return None
        row = rows[0]
        try:
            raw = self.request("GET", f"actions/artifacts/{row['id']}/zip")
            if row.get("digest") != "sha256:" + sha256(raw).hexdigest():
                return None
            with ZipFile(BytesIO(raw)) as archive:
                if (
                    archive.namelist() != ["receipt.json"]
                    or archive.infolist()[0].file_size > 16 * 1024 * 1024
                ):
                    return None
                return json.loads(archive.read("receipt.json"))
        except (RuntimeError, GitHubTransportError, ValueError, BadZipFile):
            return None

    @lru_cache(maxsize=256)
    def ancestor(self, base, head):
        return base == head or self.get(f"compare/{base}...{head}?per_page=1")[
            "status"
        ] in {"ahead", "identical"}


def history(api, now):
    groups = defaultdict(list, {key: [] for key in policy.DAILY})
    trunk = api.get("git/ref/heads/trunk")["object"]["sha"]
    for event in ("schedule", "workflow_dispatch"):
        params = urlencode(
            dict(
                branch="trunk",
                event=event,
                created=">=" + (now - LOOKBACK).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
        )
        for run in api.pages(f"actions/runs?{params}", "workflow_runs"):
            scope = policy.route(run)
            if not scope or not api.ancestor(run["head_sha"], trunk):
                continue
            # Preserve failures from earlier attempts even during a retry.
            for number in range(run["run_attempt"], 0, -1):
                path = f"actions/runs/{run['id']}/attempts/{number}"
                attempt = run if number == run["run_attempt"] else api.get(path)
                if (
                    policy.route(attempt) != scope
                    or attempt["id"] != run["id"]
                    or attempt["run_attempt"] != number
                    or attempt["head_sha"] != run["head_sha"]
                ):
                    raise ValueError("unrelated sweep attempt")
                jobs = list(api.pages(path + "/jobs", "jobs"))
                if any(
                    j["head_sha"] != run["head_sha"]
                    or j["run_id"] != run["id"]
                    or j["run_attempt"] != number
                    for j in jobs
                ):
                    raise ValueError("unrelated sweep job")
                receipt = (
                    api.fast_receipt(attempt)
                    if scope == "fast" and attempt["conclusion"] == "success"
                    else None
                )
                item = policy.inspect(scope, attempt, jobs, api.logs, receipt)
                groups[item.scope].append(item)
    for items in groups.values():
        items.sort(
            key=lambda o: (o.run["created_at"], o.run["id"], o.run["run_attempt"]),
            reverse=True,
        )
    return groups


def bot(row):
    return row["user"]["id"] == BOT and "pull_request" not in row


def ticket(api, issues, scope, kind, evidence, now):
    prefix = f"{MARKER} {scope} {kind} "
    matching = [i for i in issues if bot(i) and (i["body"] or "").startswith(prefix)]
    current = next((i for i in matching if i["state"] == "open"), None)
    if current or not evidence:
        return current
    if kind != "stale" and any(
        i.get("closed_at") and policy.timestamp(i["closed_at"]) >= evidence.time
        for i in matching
    ):
        return None
    label = {
        "defect": "P1 test failure",
        "stale": "Infrastructure overdue",
        "investigate": "Investigate incomplete validation",
    }[kind]
    body = (
        f"{prefix}{evidence.run['head_sha']} -->\n"
        f"@kburson Please triage {scope}. [Actions evidence]({evidence.link}) "
        f"on `{evidence.run['head_sha']}`.\n\n"
    )
    if kind == "defect":
        body += (
            "Use a standalone `Repairs #NUMBER` line in the repair PR body with this issue number. "
            "For verified attribution the repository owner can comment `/attribute #STORY via #PR`. "
            "Keep this defect open until a passing sweep includes the merged repair. "
            "For a fast shadow include a separate `Admission SHA` line with the reviewed planning commit."
        )
    else:
        body += "This alert does not block story closure. A complete passing sweep clears it."
    return api.write(
        "POST",
        "issues",
        title=f"[Deferred CI] {label} · {scope}",
        body=body,
        assignees=["kburson"],
        labels=["bug"] if kind == "defect" else [],
    )


def close(api, issue, passed):
    number = issue["number"]
    api.write(
        "POST",
        f"issues/{number}/comments",
        body=f"Verified [passing validation]({passed.link}) on `{passed.run['head_sha']}`.",
    )
    api.write("PATCH", f"issues/{number}", state="closed", state_reason="completed")


def attribution(api, number, notes, failed):
    for note in notes:
        if note["user"]["id"] != OWNER:
            continue
        match = re.fullmatch(
            r"/attribute #([1-9]\d*) via #([1-9]\d*)", note["body"].strip()
        )
        if not match:
            continue
        story, pr = map(int, match.groups())
        marker = f"Attributed to #{story} via #{pr}."
        if any(bot(n) and n["body"] == marker for n in notes):
            continue
        target = f"issues/{story}"
        if policy.attributed(
            api.get(target), api.get(f"pulls/{pr}"), failed, api.ancestor
        ):
            api.write("PATCH", target, state="open", state_reason="reopened")
            api.write(
                "POST",
                target + "/comments",
                body=f"Reopened for confirmed deferred defect #{number} via #{pr}.",
            )
            api.write("POST", f"issues/{number}/comments", body=marker)


def repairs(api, after):
    for p in api.pages("pulls?state=closed&sort=updated&direction=desc"):
        if p.get("updated_at") and policy.timestamp(p["updated_at"]) < after:
            return
        yield p


def repair(api, issue, scope, items):
    number = issue["number"]
    path = f"issues/{number}/comments"
    notes = list(api.pages(path))
    failed = issue["body"].splitlines()[0].split()[-2]
    if not re.fullmatch("[0-9a-f]{40}", failed):
        raise ValueError("invalid defect source")
    attribution(api, number, notes, failed)
    after = policy.timestamp(issue["created_at"])
    pr = policy.repair_for(number, repairs(api, after), after)
    if not pr or not api.ancestor(failed, pr["merge_commit_sha"]):
        return
    marker = (
        f"Requested {scope} validation for #{pr['number']} at {pr['merge_commit_sha']}."
    )
    passed = policy.repair_pass(items, pr, api.ancestor)
    if passed:
        close(api, issue, passed)
        return True
    if any(bot(n) and n["body"] == marker for n in notes):
        return
    key = "native" if scope in {"diagnostic", "qualification"} else scope
    data = {"ref": "trunk"}
    if scope in {"diagnostic", "qualification"}:
        key_input = (
            "darwin-git-observation"
            if scope == "diagnostic"
            else "c04-git-qualification"
        )
        data["inputs"] = {key_input: "true"}
    if scope == "fast":
        admission = re.search(r"(?im)^Admission ([a-f0-9]{40})\s*$", pr["body"])
        if not admission:
            return
        data["inputs"] = {"admission": admission[1]}
    api.write(
        "POST", f"actions/workflows/{policy.WORKFLOWS[key][0]}/dispatches", **data
    )
    api.write("POST", path, body=marker)


def reconcile(api, scope, items, issues, now):
    current = items[0] if items else None

    links = []
    failure = max(
        (o for o in items if o.state == "defect"), key=lambda o: o.time, default=None
    )
    alert = policy.incident(items, now, scope)
    for kind in ("defect", "investigate", "stale"):
        evidence = failure if kind == "defect" else current if alert == kind else None
        if kind == "investigate" and current and current.state == "investigate":
            evidence = current
        if kind == "stale" and alert == kind and current is None:
            # There may be no run at all for a missed slot.
            evidence = Missing(scope, now)
        issue = ticket(api, issues, scope, kind, evidence, now)
        if not issue:
            continue
        if kind == "defect" and issue in issues:
            if repair(api, issue, scope, items):
                continue
        elif (
            kind != "defect"
            and current
            and current.state == "pass"
            and current.time > policy.timestamp(issue["created_at"])
        ):
            close(api, issue, current)
            continue
        links.append(f"#{issue['number']}")
    if current and policy.retry(current):
        api.write("POST", f"actions/runs/{current.run['id']}/rerun")
    return links


class Missing:
    def __init__(self, scope, now):
        self.link = f"{policy.URL}/actions/workflows/{policy.WORKFLOWS[scope][1]}.yml"
        self.time = now
        self.run = {"head_sha": "no recent run"}


def monitor(api, now):
    binding = api.get("issues/418")
    if binding["id"] != 6538300316 or "pull_request" in binding:
        raise ValueError("wrong advisory")
    groups = history(api, now)
    issues = [
        i
        for i in api.pages(
            "issues?state=all&creator=github-actions%5Bbot%5D&sort=updated&direction=desc"
        )
        if bot(i) and (i["body"] or "").startswith(MARKER)
    ]
    for issue in issues:
        scope = issue["body"].split()[2]
        if scope in policy.REQUIRED and issue["state"] == "open":
            groups.setdefault(scope, [])
    rows = [
        BOARD,
        "## Independent validation on trunk",
        "",
        "Sweep | Platform | Last verified pass (UTC) | Latest attempt | Follow-up",
        "--- | --- | --- | --- | ---",
    ]
    for scope, items in sorted(groups.items()):
        links = reconcile(api, scope, items, issues, now)
        latest = f"[{items[0].state}]({items[0].link})" if items else "missing"
        for host in policy.REQUIRED[scope]:
            last = max(
                (o for o in items if host in o.passed),
                key=lambda o: o.time,
                default=None,
            )
            cell = (
                f"[{last.time:%Y-%m-%d %H:%M}]({last.link})"
                if last
                else "None in 7 days"
            )
            rows.append(
                f"{scope} | {host} | {cell} | {latest} | {' '.join(links) or '—'}"
            )
    rows.extend(
        [
            "",
            "Daily checks alert after 24 hours without a complete pass. "
            "Manual shadows and special Git modes have no daily deadline. "
            "Capacity delays never gate delivery.",
            "",
            f"[Monitor history]({policy.URL}/actions/workflows/deferred-sweeps.yml)",
        ]
    )
    body = "\n".join(rows)
    print(body)
    comment = next(
        (
            c
            for c in api.pages("issues/418/comments")
            if bot(c) and c["body"].startswith(BOARD)
        ),
        None,
    )
    if not comment:
        api.write("POST", "issues/418/comments", body=body)
    elif comment["body"] != body:
        api.write("PATCH", f"issues/comments/{comment['id']}", body=body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.publish and (
        os.environ.get("GITHUB_REPOSITORY_ID") != str(policy.REPO_ID)
        or os.environ.get("GITHUB_REF") != "refs/heads/trunk"
        or os.environ.get("GITHUB_WORKFLOW_REF")
        != f"{policy.REPO}/.github/workflows/deferred-sweeps.yml@refs/heads/trunk"
    ):
        parser.error("publish only from the trunk monitor")
    monitor(GitHub(args.publish), datetime.now(timezone.utc))
