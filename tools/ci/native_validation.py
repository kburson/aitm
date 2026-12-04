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
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from tools.ci.ci_artifact_custody import ActionsReads, Attempt
from tools.ci.github_transport import GhTransport

REPOSITORY = "kburson/aitm"
REPOSITORY_ID = 1450406435
WORKFLOW_ID = 440519830
WORKFLOW = ".github/workflows/native-platform-sweep.yml"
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
        None,
    ),
}
# Exact definitions that bind a job/step name to the selectors above.
WORKFLOW_BLOBS = {
    WORKFLOW: "5f2f9c8170f62df0562ca44dddcadb031af42052",
    ".github/workflows/native-macos.yml": "72f02714d820aa12694a79651bdd1970379012d3",
    ".github/workflows/effort-windows.yml": "7567afe729e72ad9667d0167ec324b7d23775c48",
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
        return [
            valid_request(json.loads(self.filesystem.read(path)))
            for path in sorted(
                self.stories.glob("*/*/retro/native-validation/*/request.json")
            )
        ]

    def observations(self):
        return [
            json.loads(self.filesystem.read(path))
            for path in sorted(
                self.stories.glob("*/*/retro/native-validation/*/run-*.json")
            )
        ]

    def observe(self, request, observation, *, ancestor, repair=None):
        request = valid_request(request)
        if request not in self.requests():
            raise ValueError("register the request before reconciliation")
        tested = observation["tested"]
        if not revision(tested) or not ancestor(request["landed"], tested):
            raise ValueError("tested source does not descend from the landed request")
        if not set(observation["checks"]) <= set(request["checks"]):
            raise ValueError("observation contains an unrequested check")

        run, attempt = observation["run"], observation["attempt"]
        Attempt(run, attempt)
        observation = observation | {
            "clears": [],
            "request": request["id"],
            "story": request["story"],
        }
        if repair:
            if not revision(repair) or not ancestor(repair, tested):
                raise ValueError("tested source does not contain the named repair")
            failures = self.status(utc(observation["observed_at"]))["hold"]
            observation["clears"] = sorted(
                item["id"]
                for item in failures
                if repairs(item, observation, repair, ancestor)
            )
            if not observation["clears"]:
                # An exact replay must preserve the original clearing references.
                previous = [
                    record["clears"]
                    for record in self.observations()
                    if record["request"] == request["id"]
                    and record["run"] == run
                    and record["attempt"] == attempt
                    and record.get("repair") == repair
                ]
                if len(previous) != 1:
                    raise ValueError(
                        "attempt does not verify a repair of an active failure"
                    )
                observation["clears"] = previous[0]
            observation["repair"] = repair

        path = self.directory(request) / f"run-{run}-{attempt}-{key(observation)}.json"
        self.filesystem.write_once(path, canonical(observation))
        return path

    def status(self, now):
        observations = self.observations()
        cleared = {
            item for observation in observations for item in observation["clears"]
        }
        holds = {}
        queue = []
        for request in self.requests():
            records = [
                observation
                for observation in observations
                if (observation["story"], observation["request"])
                == (request["story"], request["id"])
            ]
            records.sort(
                key=lambda item: (
                    item["run"],
                    item["attempt"],
                    utc(item["observed_at"]),
                )
            )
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
                        [record["run"], record["attempt"], selector, result["tests"]]
                    )
                    if id_ in cleared:
                        continue
                    hold = holds.setdefault(
                        id_,
                        {
                            "id": id_,
                            "source": record["tested"],
                            "run": record["run"],
                            "attempt": record["attempt"],
                            "check": selector,
                            "tests": result["tests"],
                            "stories": [],
                            "owners": [],
                        },
                    )
                    hold["stories"] = sorted(set(hold["stories"]) | {request["story"]})
                    hold["owners"] = sorted(set(hold["owners"]) | {request["owner"]})
                if not any(result["state"] == "success" for _, result in results):
                    current = results[-1] if results else None
                    pending.append(
                        {
                            "check": selector,
                            "state": current[1]["state"] if current else "pending",
                            "run": current[0]["run"] if current else None,
                            "attempt": current[0]["attempt"] if current else None,
                        }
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
        return {"hold": list(holds.values()), "queue": queue}


def repairs(item, observation, repair, ancestor):
    result = observation["checks"].get(item["check"], {})
    return (
        result.get("state") == "success"
        and set(item["tests"]) <= set(result.get("tests", ()))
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
        elif conclusion == "success" and member is None:
            result = {"state": "success"}
        elif conclusion in {"success", "failure"} and member:
            result = report(selector) or {"state": "infrastructure"}
            if result["state"] != conclusion:
                result = {"state": "infrastructure"}
        else:
            result = {"state": "infrastructure"}
        if (
            matching
            and matching[0]["conclusion"]
            in {
                "timed_out",
                "startup_failure",
                "action_required",
            }
            and result["state"] == "pending"
        ):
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
        if case.find("error") is not None:
            incomplete = True
        elif case.find("failure") is not None:
            failed.add(name)
        elif case.find("skipped") is not None:
            incomplete = True
        else:
            passed.add(name)
    if failed:
        return {"state": "failure", "tests": sorted(failed)}
    if passed and not incomplete:
        return {"state": "success", "tests": sorted(passed)}
    return None


class Sweep:
    """Read one explicitly selected attempt through existing Actions custody."""

    def __init__(self, transport):
        self.transport = transport
        self.reads = ActionsReads(transport, REPOSITORY_ID)

    def data(self, route):
        return json.loads(self.transport.rest(route))

    def ancestor(self, base, head):
        if not revision(base) or not revision(head):
            raise ValueError("comparison requires complete Git object IDs")
        comparison = self.data(f"compare/{base}...{head}?per_page=1")
        return (
            comparison["status"] in {"ahead", "identical"}
            and comparison["merge_base_commit"]["sha"] == base
        )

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
            result = pytest_result(archive.read(matches[0]))
        if result:
            return result | {"artifact": artifact_id, "digest": digest}
        return None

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
            for path, expected in WORKFLOW_BLOBS.items():
                if self.data(f"contents/{path}?ref={tested}")["sha"] != expected:
                    raise ValueError(f"unreviewed selector definition at {path}")
            jobs = self.reads.jobs(attempt)
            if any(job["head_sha"] != tested for job in jobs):
                raise ValueError("native sweep jobs disagree with the tested source")
            checks = inspect_jobs(
                jobs,
                request["checks"],
                lambda selector: self.artifact_report(attempt, tested, selector),
            )
        return {
            "run": attempt.run,
            "attempt": attempt.number,
            "tested": tested,
            "observed_at": run["updated_at"],
            "checks": checks,
        }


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
            report = ledger.status(datetime.now(UTC))
            print(canonical(report).decode(), end="")
            return int(args.command == "admit" and not admitted(report, args.purpose))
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
