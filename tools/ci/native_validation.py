"""Register deferred native requests and reconcile isolated sweep evidence."""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from tools.ci.ci_artifact_custody import ActionsReads, Attempt
from tools.ci.github_transport import GhTransport, GitHubTransportError

REPOSITORY = "kburson/aitm"
REPOSITORY_ID = 1450406435
WORKFLOW_ID = 440519830
WORKFLOW = ".github/workflows/native-platform-sweep.yml"
MAC_WORKFLOW = ".github/workflows/native-macos.yml"
WINDOWS_WORKFLOW = ".github/workflows/effort-windows.yml"
MAC_JOB = "macos / Darwin ACL, FSEvents and atomic rename"
WINDOWS_JOB = "windows / Windows wheel and canonical bytes"
CHECKS = {
    "darwin-filesystem": (
        MAC_JOB,
        "Test native filesystem behavior",
        "native-macos",
        "native-macos.xml",
    ),
    "windows-wheel": (
        WINDOWS_JOB,
        "Verify canonical installed wheel output",
        "native-windows",
        "native-windows-wheel.xml",
    ),
    "windows-ntfs": (
        WINDOWS_JOB,
        "Qualify native NTFS with the installed wheel",
        "native-windows",
        "native-windows-ntfs.xml",
    ),
    "windows-observer": (
        WINDOWS_JOB,
        "Calibrate the owned process observer and measure the same NTFS contract",
        "native-windows",
        "windows-git-observation.json",
    ),
}
# Exact definitions that bind a job/step name to the selectors above.
WORKFLOW_BLOBS = {
    WORKFLOW: "5f2f9c8170f62df0562ca44dddcadb031af42052",
    MAC_WORKFLOW: "72f02714d820aa12694a79651bdd1970379012d3",
    WINDOWS_WORKFLOW: "7567afe729e72ad9667d0167ec324b7d23775c48",
}
MAX_ARTIFACT = 2**22
STALE_AFTER = timedelta(days=1)
OID = re.compile(r"[0-9a-f]{40}")


def utc(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() != timedelta(0):
        raise ValueError("timestamp must use UTC")
    return stamp


def positive(value):
    return type(value) is int and value > 0


def revision(value):
    return isinstance(value, str) and OID.fullmatch(value) is not None


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def key(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def valid_request(request):
    if set(request) != {
        "id",
        "pr",
        "story",
        "landed",
        "registered_at",
        "slot",
        "owner",
        "checks",
    }:
        raise ValueError("incomplete deferred request")
    checks = request["checks"]
    if (
        not positive(request["story"])
        or not positive(request["pr"])
        or not revision(request["landed"])
        or not re.fullmatch(r"[\w./:-]{1,160}", request["id"], re.ASCII)
        or not re.fullmatch(r"[\w-]{1,80}", request["owner"], re.ASCII)
        or not isinstance(checks, list)
        or not checks
        or set(checks) - CHECKS.keys()
        or len(set(checks)) != len(checks)
        or utc(request["slot"]) < utc(request["registered_at"])
    ):
        raise ValueError("invalid deferred request")
    return request


class ReceiptFilesystem:
    """Read selected request inputs and atomically publish planning receipts."""

    def read(self, path):
        return path.read_bytes()

    def write_once(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent) as staging:
            staging.write(payload)
            staging.flush()
            os.fsync(staging.fileno())
            try:
                os.link(staging.name, path)
            except FileExistsError:
                if self.read(path) != payload:
                    raise ValueError(f"conflicting record at {path}") from None


RECEIPT_FILESYSTEM = ReceiptFilesystem()


class Ledger:
    """Retained request and observation files in the planning checkout."""

    def __init__(self, planning, filesystem=RECEIPT_FILESYSTEM):
        self.filesystem = filesystem
        self.stories = Path(planning) / ".aitm" / "stories"

    def directory(self, request):
        story = request["story"]
        return (
            self.stories
            / f"{story // 100:03d}"
            / str(story)
            / "retro"
            / "native-validation"
            / key(request["id"])
        )

    def register(self, request):
        request = valid_request(request)
        path = self.directory(request) / "request.json"
        self.filesystem.write_once(path, canonical(request))
        return path

    def requests(self):
        requests = []
        for path in sorted(
            self.stories.glob("*/*/retro/native-validation/*/request.json")
        ):
            request = valid_request(json.loads(self.filesystem.read(path)))
            if path.parent != self.directory(request):
                raise ValueError("retained request does not match its path")
            requests.append(request)
        return requests

    def observation_path(self, request, observation):
        run, attempt = observation["run"], observation["attempt"]
        return self.directory(request) / f"run-{run}-{attempt}-{key(observation)}.json"

    def observations(self):
        requests = {(item["story"], item["id"]): item for item in self.requests()}
        records = []
        for path in sorted(
            self.stories.glob("*/*/retro/native-validation/*/run-*.json")
        ):
            payload = self.filesystem.read(path)
            observation = json.loads(payload)
            request = requests.get((observation["story"], observation["request"]))
            if (
                request is None
                or path != self.observation_path(request, observation)
                or payload != canonical(observation)
                or not set(observation["checks"]) <= set(request["checks"])
                or bool(observation["clears"]) != revision(observation.get("repair"))
            ):
                raise ValueError(
                    "retained observation does not match its request or path"
                )
            records.append(observation)
        return records

    def observe(self, request, observation, *, ancestor, repair=None):
        request = valid_request(request)
        if request not in self.requests():
            raise ValueError("register the request before reconciliation")
        tested = observation["tested"]
        if not revision(tested) or not ancestor(request["landed"], tested):
            raise ValueError("tested source does not descend from the landed request")
        if not set(observation["checks"]) <= set(request["checks"]):
            raise ValueError("observation contains an unrequested check")

        Attempt(observation["run"], observation["attempt"])
        observation = observation | {
            "clears": [],
            "request": request["id"],
            "story": request["story"],
        }
        if repair:
            if not revision(repair) or not ancestor(repair, tested):
                raise ValueError("tested source does not contain the named repair")
            observation["repair"] = repair
            previous = [
                record
                for record in self.observations()
                if record | {"clears": []} == observation
            ]
            if previous:
                return self.observation_path(request, previous[0])
            failures = self.status(utc(observation["observed_at"]))["hold"]
            observation["clears"] = sorted(
                item["id"]
                for item in failures
                if (
                    repairs(item, observation, repair, ancestor)
                    and order(item) < order(observation)
                )
            )
            if not observation["clears"]:
                raise ValueError(
                    "attempt does not verify a repair of an active failure"
                )

        path = self.observation_path(request, observation)
        self.filesystem.write_once(path, canonical(observation))
        return path

    def status(self, now):
        observations = self.observations()
        holds = {}
        queue = []
        infrastructure = []
        for request in self.requests():
            records = [
                observation
                for observation in observations
                if (observation["story"], observation["request"])
                == (request["story"], request["id"])
            ]
            records.sort(key=order)
            pending = []
            for selector in request["checks"]:
                results = [
                    (record, record["checks"][selector])
                    for record in records
                    if selector in record["checks"]
                ]
                for record, result in results:
                    if result["state"] != "failure":
                        continue
                    id_ = key(
                        [
                            record["run"],
                            record["attempt"],
                            record["tested"],
                            selector,
                            result["tests"],
                        ]
                    )
                    hold = holds.setdefault(
                        id_,
                        {
                            "id": id_,
                            "source": record["tested"],
                            "run": record["run"],
                            "attempt": record["attempt"],
                            "observed_at": record["observed_at"],
                            "check": selector,
                            "tests": result["tests"],
                            "stories": [],
                            "owners": [],
                        },
                    )
                    hold["stories"] = sorted(set(hold["stories"]) | {request["story"]})
                    hold["owners"] = sorted(set(hold["owners"]) | {request["owner"]})
                latest_diagnostic = next(
                    (
                        (record, result)
                        for record, result in reversed(results)
                        if result["state"] != "pending"
                    ),
                    None,
                )
                if (
                    latest_diagnostic
                    and latest_diagnostic[1]["state"] == "infrastructure"
                ):
                    record, result = latest_diagnostic
                    infrastructure.append(
                        {
                            "story": request["story"],
                            "request": request["id"],
                            "owner": request["owner"],
                            "check": selector,
                            "run": record["run"],
                            "attempt": record["attempt"],
                            "source": record["tested"],
                            "reason": result.get(
                                "reason", "native check did not complete"
                            ),
                        }
                    )
                if not any(result["state"] == "success" for _, result in results):
                    current = results[-1] if results else None
                    pending.append(
                        {
                            "check": selector,
                            "state": current[1]["state"] if current else "pending",
                            "run": current[0]["run"] if current else None,
                            "attempt": current[0]["attempt"] if current else None,
                        }
                        | (
                            {"reason": current[1]["reason"]}
                            if current and "reason" in current[1]
                            else {}
                        )
                    )
            if pending:
                queue.append(
                    {
                        "request": request["id"],
                        "story": request["story"],
                        "owner": request["owner"],
                        "state": "scheduled — deferred",
                        "slot": request["slot"],
                        "stale": now >= utc(request["slot"]) + STALE_AFTER,
                        "checks": pending,
                    }
                )
        for observation in observations:
            for id_ in observation["clears"]:
                item = holds.get(id_)
                if (
                    item is None
                    or order(observation) <= order(item)
                    or not repaired_tests(item, observation)
                    or item["source"] == observation["repair"]
                ):
                    raise ValueError(
                        "retained clearing does not match a verified failure"
                    )
        cleared = {id_ for record in observations for id_ in record["clears"]}
        return {
            "hold": [item for id_, item in holds.items() if id_ not in cleared],
            "queue": queue,
            "infrastructure": infrastructure,
        }


def order(observation):
    return utc(observation["observed_at"]), observation["run"], observation["attempt"]


def repaired_tests(item, observation):
    result = observation["checks"].get(item["check"], {})
    return result.get("state") == "success" and set(item["tests"]) <= set(
        result.get("tests", ())
    )


def repairs(item, observation, repair, ancestor):
    return (
        repaired_tests(item, observation)
        and item["source"] != repair
        and ancestor(item["source"], repair)
    )


def admitted(status, purpose):
    return purpose in {"repair", "revalidation"} or not status["hold"]


def inspect_jobs(jobs, selectors, report):
    checks = {}
    for selector in selectors:
        job_name, step_name, _, member = CHECKS[selector]
        matching = [job for job in jobs if job["name"] == job_name]
        steps = [
            step
            for job in matching
            for step in job["steps"]
            if step["name"] == step_name
        ]
        if len(matching) > 1 or len(steps) > 1:
            raise ValueError("ambiguous native sweep job or step")
        conclusion = steps[0]["conclusion"] if steps else None
        if conclusion in (None, "skipped", "cancelled"):
            result = {"state": "pending"}
        elif conclusion in {"success", "failure"} and member:
            try:
                observed = report(selector)
            except (
                ValueError,
                RuntimeError,
                OSError,
                KeyError,
                TypeError,
                BadZipFile,
                ElementTree.ParseError,
            ) as error:
                result = {"state": "infrastructure", "reason": str(error)}
            else:
                result = (
                    observed
                    if observed and observed["state"] == conclusion
                    else {
                        "state": "infrastructure",
                        "reason": "test report did not verify the step outcome",
                    }
                )
        else:
            result = {"state": "infrastructure"}
        if matching and result["state"] == "pending":
            job = matching[0]
            test_steps = {
                step for name, step, _, _ in CHECKS.values() if name == job_name
            }
            failed_setup = any(
                step["conclusion"] == "failure" and step["name"] not in test_steps
                for step in job["steps"]
            )
            if failed_setup or job["conclusion"] in {
                "timed_out",
                "startup_failure",
                "action_required",
            }:
                result = {"state": "infrastructure"}
        checks[selector] = result
    return checks


def pytest_result(raw):
    if b"<!" in raw:
        raise ValueError("test report contains an unsupported XML declaration")
    root = ElementTree.fromstring(raw)
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("unexpected native test report")
    passed, failed = set(), set()
    incomplete = False
    for case in root.iter("testcase"):
        name = "::".join((case.attrib["classname"], case.attrib["name"]))
        if case.find("failure") is not None:
            failed.add(name)
        elif case.find("error") is not None or case.find("skipped") is not None:
            incomplete = True
        else:
            passed.add(name)
    if failed:
        return {"state": "failure", "tests": sorted(failed)}
    if passed and not incomplete:
        return {"state": "success", "tests": sorted(passed)}
    return None


def windows_observer_result(raw, tested):
    report = json.loads(raw)
    if (
        report["schema"] != "aitm.windows-git-processes/v1"
        or report.get("source", {}).get("commit") != tested
    ):
        return None
    tests = report.get("ntfs_tests")
    if report["status"] == "calibrated":
        return tests if tests and tests["state"] == "success" else {"state": "success"}
    if tests and tests["state"] == "failure" and tests["tests"]:
        return tests
    return None


class Sweep:
    """Read one explicitly selected attempt through existing Actions custody."""

    def __init__(self, transport):
        self.transport = transport
        self.reads = ActionsReads(transport, REPOSITORY_ID)
        self.comparisons = {}

    def data(self, route):
        return json.loads(self.transport.rest(route))

    def ancestor(self, base, head):
        if not revision(base) or not revision(head):
            raise ValueError("comparison requires complete Git object IDs")
        pair = base, head
        if pair not in self.comparisons:
            comparison = self.data(f"compare/{base}...{head}?per_page=1")
            self.comparisons[pair] = (
                comparison["status"] in {"ahead", "identical"}
                and comparison["merge_base_commit"]["sha"] == base
            )
        return self.comparisons[pair]

    def recent(self, earliest):
        query = urlencode(
            {
                "branch": "trunk",
                "created": f">={utc(earliest).date().isoformat()}",
                "per_page": 100,
            }
        )
        route = f"actions/workflows/{WORKFLOW_ID}/runs?{query}"
        pages = self.transport.rest_pages(route, repository_id=REPOSITORY_ID)
        runs = [run for page in pages for run in page["workflow_runs"]]
        if (
            not pages
            or len(runs) != pages[0]["total_count"]
            or len({run["id"] for run in runs}) != len(runs)
        ):
            raise ValueError("native sweep run history is incomplete")
        attempts = []
        for run in runs:
            latest = Attempt(run["id"], run["run_attempt"])
            last = latest.number if run["status"] == "completed" else latest.number - 1
            for number in range(1, last + 1):
                attempts.append(
                    (Attempt(latest.run, number), run["head_sha"], run["created_at"])
                )
        return attempts

    def artifact_report(self, attempt, tested, selector):
        _, _, prefix, member = CHECKS[selector]
        name = f"{prefix}-{tested}-a{attempt.number}"
        route = f"actions/runs/{attempt.run}/artifacts?name={name}&per_page=100"
        rows = [
            artifact
            for page in self.transport.rest_pages(route, repository_id=REPOSITORY_ID)
            for artifact in page["artifacts"]
            if artifact["name"] == name
        ]
        if not rows:
            return None
        if len(rows) != 1:
            raise ValueError("ambiguous native sweep report")
        row = rows[0]
        size, digest, artifact_id = row["size_in_bytes"], row["digest"], row["id"]
        binding = row["workflow_run"]
        if (
            row["expired"] is not False
            or not positive(size)
            or size > MAX_ARTIFACT
            or not positive(artifact_id)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest or "")
            or any(
                binding.get(field) != expected
                for field, expected in {
                    "id": attempt.run,
                    "repository_id": REPOSITORY_ID,
                    "head_repository_id": REPOSITORY_ID,
                    "head_sha": tested,
                }.items()
            )
        ):
            raise ValueError("native report metadata does not match the exact attempt")
        raw = self.transport.rest(f"actions/artifacts/{artifact_id}/zip", max_body=size)
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest[7:]:
            raise ValueError("native report archive failed its digest or size check")
        with ZipFile(BytesIO(raw)) as archive:
            matches = [
                entry for entry in archive.infolist() if entry.filename == member
            ]
            if not matches:
                return None
            if len(matches) != 1 or matches[0].file_size > MAX_ARTIFACT:
                raise ValueError("invalid native report ZIP member")
            data = archive.read(matches[0])
        result = (
            windows_observer_result(data, tested)
            if selector == "windows-observer"
            else pytest_result(data)
        )
        if result:
            return result | {"artifact": artifact_id, "digest": digest}
        return None

    def workflow_matches(self, path, tested):
        try:
            blob = self.data(f"contents/{path}?ref={tested}")["sha"]
        except GitHubTransportError as error:
            if error.kind == "not-found" and error.status == 404:
                return False
            raise
        return blob == WORKFLOW_BLOBS[path]

    def inspect(self, request, attempt):
        run = self.reads.attempt(attempt)
        tested = run["head_sha"]
        if (
            not revision(tested)
            or run["workflow_id"] != WORKFLOW_ID
            or run["path"] != WORKFLOW
            or run["head_branch"] != "trunk"
            or run["event"] not in {"schedule", "workflow_dispatch"}
            or run["repository"]["id"] != REPOSITORY_ID
            or run["head_repository"]["id"] != REPOSITORY_ID
            or utc(run["created_at"]) < utc(request["registered_at"])
        ):
            raise ValueError("unrelated native sweep attempt")
        trunk = self.data("git/ref/heads/trunk")["object"]["sha"]
        if not self.ancestor(tested, trunk):
            raise ValueError("tested source is outside the current trunk history")

        if run["status"] != "completed" or run["conclusion"] in {
            "cancelled",
            "skipped",
            "neutral",
            "stale",
        }:
            checks = {selector: {"state": "pending"} for selector in request["checks"]}
        elif run["conclusion"] not in {"success", "failure"}:
            checks = {
                selector: {"state": "infrastructure"} for selector in request["checks"]
            }
        else:
            jobs = self.reads.jobs(attempt)
            if any(job["head_sha"] != tested for job in jobs):
                raise ValueError("native sweep jobs disagree with the tested source")
            selectors = {
                selector: MAC_WORKFLOW
                if CHECKS[selector][0] == MAC_JOB
                else WINDOWS_WORKFLOW
                for selector in request["checks"]
            }
            if self.workflow_matches(WORKFLOW, tested):
                changed = {
                    path
                    for path in set(selectors.values())
                    if not self.workflow_matches(path, tested)
                }
            else:
                changed = {WORKFLOW}
            unavailable = {
                selector: {
                    "state": "unverified",
                    "reason": f"unreviewed selector definition at {WORKFLOW if WORKFLOW in changed else path}",
                }
                for selector, path in selectors.items()
                if WORKFLOW in changed or path in changed
            }
            checks = (
                inspect_jobs(
                    jobs,
                    [item for item in selectors if item not in unavailable],
                    lambda selector: self.artifact_report(attempt, tested, selector),
                )
                | unavailable
            )

        return {
            "run": attempt.run,
            "attempt": attempt.number,
            "tested": tested,
            "observed_at": run["updated_at"],
            "checks": checks,
        }


def refresh(ledger, sweep):
    """Check for new completed sweeps before an operator admits ordinary work."""
    requests = ledger.requests()
    if not requests:
        return []
    latest = min(requests, key=lambda request: utc(request["registered_at"]))
    records = ledger.observations()
    known = {
        (record["story"], record["request"], record["run"], record["attempt"])
        for record in records
        if any(
            result["state"] in {"success", "failure"}
            for result in record["checks"].values()
        )
        and all(
            result["state"] not in {"infrastructure", "unverified"}
            for result in record["checks"].values()
        )
    }
    warnings = []
    for attempt, tested, created in sweep.recent(latest["registered_at"]):
        for request in requests:
            identity = request["story"], request["id"], attempt.run, attempt.number
            if identity in known or utc(created) < utc(request["registered_at"]):
                continue
            try:
                if sweep.ancestor(request["landed"], tested):
                    observation = sweep.inspect(request, attempt)
                    ledger.observe(request, observation, ancestor=sweep.ancestor)
            except (
                ValueError,
                RuntimeError,
                OSError,
                KeyError,
                TypeError,
                BadZipFile,
                ElementTree.ParseError,
            ) as error:
                warnings.append(f"Run {attempt.run} attempt {attempt.number}: {error}")
    latest_selector_evidence = {}
    records = sorted(ledger.observations(), key=order)
    for record in records:
        for selector, result in record["checks"].items():
            state = result["state"]
            if state not in {"unverified", "success", "failure"}:
                continue
            scope = record["story"], record["request"], selector
            previous = latest_selector_evidence.get(scope)
            if (
                previous
                and order(previous[0]) == order(record)
                and state == "unverified"
            ):
                continue
            latest_selector_evidence[scope] = record, result
    warnings.extend(
        f"Run {record['run']} attempt {record['attempt']}, {selector}: {result['reason']}"
        for (_, _, selector), (record, result) in latest_selector_evidence.items()
        if result["state"] == "unverified"
    )
    return warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--planning", type=Path, required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    register = sub.add_parser("register")
    register.add_argument("request", type=Path)
    reconcile = sub.add_parser("reconcile")
    reconcile.add_argument("story", type=int)
    reconcile.add_argument("request")
    reconcile.add_argument("run", type=int)
    reconcile.add_argument("attempt", type=int)
    reconcile.add_argument("--repair")
    sub.add_parser("status")
    admission = sub.add_parser("admit")
    admission.add_argument("purpose", choices=("ordinary", "repair", "revalidation"))
    args = parser.parse_args(argv)
    try:
        ledger = Ledger(args.planning)
        if not ledger.stories.is_dir():
            raise ValueError("a planning checkout containing .aitm/stories is required")
        if args.command == "register":
            result = ledger.register(json.loads(RECEIPT_FILESYSTEM.read(args.request)))
        elif args.command == "reconcile":
            (request,) = [
                item
                for item in ledger.requests()
                if (item["story"], item["id"]) == (args.story, args.request)
            ]
            sweep = Sweep(GhTransport.from_cli(REPOSITORY))
            observation = sweep.inspect(request, Attempt(args.run, args.attempt))
            result = ledger.observe(
                request, observation, ancestor=sweep.ancestor, repair=args.repair
            )
        else:
            warnings = []
            if args.command == "admit" and ledger.requests():
                try:
                    warnings = refresh(ledger, Sweep(GhTransport.from_cli(REPOSITORY)))
                except (
                    ValueError,
                    RuntimeError,
                    OSError,
                    KeyError,
                    TypeError,
                ) as error:
                    warnings = [str(error)]
            report = ledger.status(datetime.now(UTC))
            if warnings:
                report["evidence_warnings"] = warnings
            print(canonical(report).decode(), end="")
            if args.command == "admit" and args.purpose == "ordinary":
                if not admitted(report, args.purpose):
                    return 1
                if warnings:
                    return 2
            return 0
        print(result)
        return 0
    except (
        ValueError,
        RuntimeError,
        OSError,
        KeyError,
        TypeError,
        BadZipFile,
        ElementTree.ParseError,
    ) as error:
        print(f"Native validation unavailable: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
