Round 2/20 of the SAME #1457 source XPR. NO tools, shell, files, external access, delegation or tool requests. Codex author, Grok 4.7 High reviewer. The first request lacked a verdict. All 6 ordered chunks are exact concatenable bytes of full-1.diff for head cefec159c90944f6863cea0654e8423705509b17 against base 8620726aa297177c963ebdc5da6d9f9e75466b2d.
Transmission only. Retain part 1 of 6 for the final review. Reply only with ACK-1 and the last sentinel, without analysis or tools. Do not attempt verdict until all six parts have arrived and I explicitly request it.
BEGIN-1
diff --git a/checker.py b/checker.py
new file mode 100644
index 0000000000000000000000000000000000000000..b7af488e42f09d9c693a634bea6e2eb89d68c3c7
--- /dev/null
+++ b/checker.py
@@ -0,0 +1,14 @@
+"""Run all isolated fixture checks without provider access or dependencies."""
+
+from pathlib import Path
+import unittest
+
+suite = unittest.defaultTestLoader.discover(
+    str(Path(__file__).parent / "tools/board_sync/tests")
+)
+result = unittest.TextTestRunner(verbosity=2).run(suite)
+print(
+    f"Blocked-By fixture checks: {result.testsRun} run, {len(result.skipped)} skipped"
+)
+if not result.wasSuccessful() or result.testsRun == 0 or result.skipped:
+    raise SystemExit(1)
diff --git a/pyproject.toml b/pyproject.toml
new file mode 100644
index 0000000000000000000000000000000000000000..85af271c4beffa1ce0328e326f72c4d66cdd2da7
--- /dev/null
+++ b/pyproject.toml
@@ -0,0 +1,5 @@
+[project]
+name = "fixture-board-preview"
+version = "0.1.0"
+requires-python = ">=3.13"
+dependencies = []
diff --git a/tools/board_sync/blocked_by.py b/tools/board_sync/blocked_by.py
new file mode 100644
index 0000000000000000000000000000000000000000..aa3e8c707e8df61af2051b920dea1c309f1d6c7e
--- /dev/null
+++ b/tools/board_sync/blocked_by.py
@@ -0,0 +1,452 @@
+"""Project the planning dependency graph into the AITM Blocked-By issue field."""
+
+import argparse
+import json
+import os
+import re
+import shutil
+import subprocess
+import sys
+import time
+from collections.abc import Callable
+from dataclasses import dataclass
+from functools import cache
+from pathlib import Path
+from uuid import uuid4
+
+from tools.board_sync.graphql_reads import BoardGraphQLReads, Query
+from tools.board_sync.graphql_writes import BoardGraphQLWrites, MutationMismatch
+from tools.ci.github_transport import GhTransport
+from tools.ci.path_map import TrustedGit
+
+REPOSITORY = "kburson/aitm"
+BRANCH = "refs/heads/planning"
+ISSUE_FIELD_ID = "IFT_kgDOAvni2w"
+PROJECTION = ".aitm/board/blocked-by.json"
+STORY_PATH = re.compile(r"\.aitm/stories/[0-9]{3}/([1-9][0-9]*)/story\.md")
+
+
+@dataclass(frozen=True)
+class Story:
+    blockers: tuple[int, ...]
+    done: bool
+
+
+@dataclass(frozen=True)
+class Issue:
+    node_id: str
+    open: bool
+    value: str | None
+
+
+def read_story(text: str, number: int) -> Story:
+    lines = text.splitlines()
+    if not lines or lines[0] != "---" or "---" not in lines[1:]:
+        raise ValueError(f"#{number} has no frontmatter")
+    header = {}
+    for line in lines[1 : lines.index("---", 1)]:
+        key, separator, value = line.partition(":")
+        if separator and key in {"id", "state", "blocked-by"}:
+            if key in header:
+                raise ValueError(f"#{number} has duplicate {key} frontmatter")
+            header[key] = value.strip()
+    if header.get("id") != str(number) or not header.get("state"):
+        raise ValueError(f"#{number} has invalid story identity or state")
+    blockers = json.loads(header.get("blocked-by", "null"))
+    if (
+        not isinstance(blockers, list)
+        or any(type(blocker) is not int or blocker <= 0 for blocker in blockers)
+        or len(set(blockers)) != len(blockers)
+    ):
+        raise ValueError(f"#{number} has invalid blocked-by frontmatter")
+    state = header["state"].strip("\"'").lower()
+    return Story(tuple(blockers), state == "done")
+
+
+def project(
+    stories: dict[int, Story], open_issues: set[int]
+) -> dict[int, tuple[int, ...]]:
+    visiting = set()
+
+    @cache
+    def ancestors(number: int) -> frozenset[int]:
+        if number in visiting:
+            raise ValueError(f"Dependency cycle at #{number}")
+        visiting.add(number)
+        upstream = set()
+        for blocker in stories[number].blockers:
+            if blocker not in stories:
+                raise ValueError(f"#{number} declares unknown blocker #{blocker}")
+            upstream.update(ancestors(blocker))
+            if blocker in open_issues and number in open_issues:
+                upstream.add(blocker)
+        visiting.remove(number)
+        # Validate the whole graph, and only use paths made of open issues for reduction.
+        return frozenset(upstream) if number in open_issues else frozenset()
+
+    for number in stories:
+        ancestors(number)
+    result = {}
+    for number, story in sorted(stories.items()):
+        direct = set(story.blockers) & open_issues
+        redundant = set().union(*(ancestors(blocker) for blocker in direct))
+        result[number] = (
+            tuple(sorted(direct - redundant))
+            if number in open_issues and not story.done
+            else ()
+        )
+    return result
+
+
+def command(*args: str, data: str | None = None) -> bytes:
+    result = subprocess.run(
+        args,
+        input=data.encode() if data is not None else None,
+        capture_output=True,
+        timeout=120,
+        check=False,
+    )
+    if result.returncode:
+        raise RuntimeError(
+            result.stderr.decode(errors="replace").strip()
+            or f"{args[0]} exited with {result.returncode}"
+        )
+    return result.stdout
+
+
+@dataclass(frozen=True, slots=True)
+class PlanningEntry:
+    path: str
+    mode: str
+    kind: str
+    oid: str
+
+
+class PlanningGit:
+    """Select the Git runtime, fetch an exact planning commit and read its blobs."""
+
+    def __init__(
+        self,
+        *,
+        executable: Path | None = None,
+        run: Callable[..., bytes] | None = None,
+        objects: TrustedGit | None = None,
+    ):
+        if executable is not None and not executable.is_absolute():
+            raise ValueError("Expected an absolute planning Git executable")
+        self._executable = "git" if executable is None else str(executable)
+        self._run = command if run is None else run
+        self._objects = objects
+
+    def _git(self, *args: str) -> str:
+        return self._run(self._executable, *args).decode()
+
+    def _reader(self) -> TrustedGit:
+        if self._objects is None:
+            executable = shutil.which(self._executable)
+            if executable is None:
+                raise RuntimeError("Planning Git is unavailable")
+            self._objects = TrustedGit(
+                Path.cwd(), executable=Path(executable).resolve(strict=True)
+            )
+        return self._objects
+
+    def fetch(self, remote: str, ref: str) -> str:
+        if remote.startswith("-") or not ref.startswith("refs/heads/"):
+            raise ValueError("Planning remote and ref must be literal names")
+        self._git("check-ref-format", ref)
+        depth = (
+            ("--depth=1",)
+            if self._git("rev-parse", "--is-shallow-repository").strip() == "true"
+            else ()
+        )
+        destination = f"refs/aitm/board-fetch/{uuid4().hex}"
+        try:
+            self._git(
+                "fetch",
+                "--no-tags",
+                "--no-write-fetch-head",
+                "--refmap=",
+                *depth,
+                "--",
+                remote,
+                f"{ref}:{destination}",
+            )
+            pin = self._reader().private_commit(destination)
+        finally:
+            self._git("update-ref", "-d", destination)
+        if not re.fullmatch(r"[0-9a-f]{40}", pin):
+            raise ValueError("Expected an exact planning commit")
+        return pin
+
+    def tree(self, pin: str, *paths: str) -> tuple[PlanningEntry, ...]:
+        return tuple(
+            PlanningEntry(entry.path.decode(), entry.mode, entry.kind, entry.object_id)
+            for entry in self._reader().entries(pin, *paths)
+        )
+
+    def read(self, entry: PlanningEntry) -> str:
+        if (
+            entry.mode != "100644"
+            or entry.kind != "blob"
+            or not re.fullmatch(r"[0-9a-f]{40}", entry.oid)
+        ):
+            raise ValueError(f"Expected a regular file at {entry.path}")
+        return self._reader().blob(entry.oid).decode()
+
+
+def read_planning_files(
+    remote: str,
+    ref: str,
+    extra_paths: tuple[str, ...] = (),
+    *,
+    git_reader: PlanningGit | None = None,
+) -> tuple[str, dict[str, str]]:
+    reader = PlanningGit() if git_reader is None else git_reader
+    head = reader.fetch(remote, ref)
+    files = {
+        entry.path: reader.read(entry)
+        for entry in reader.tree(head, ".aitm/stories", PROJECTION, *extra_paths)
+        if STORY_PATH.fullmatch(entry.path) or entry.path in (PROJECTION, *extra_paths)
+    }
+    return head, files
+
+
+def story_paths(files: dict[str, str]) -> dict[int, str]:
+    paths = {}
+    for path in files:
+        if not (match := STORY_PATH.fullmatch(path)):
+            continue
+        number = int(match[1])
+        if number in paths:
+            raise ValueError(f"Unexpected story path {path}")
+        paths[number] = path
+    if not paths:
+        raise ValueError("The planning commit contains no story records")
+    return paths
+
+
+def read_planning() -> tuple[str, dict[int, Story], str | None]:
+    head, files = read_planning_files("origin", BRANCH)
+    stories = {
+        number: read_story(files[path], number)
+        for number, path in story_paths(files).items()
+    }
+    return head, stories, files.get(PROJECTION)
+
+
+class GitHub:
+    def __init__(
+        self,
+        repository: str = REPOSITORY,
+        ref: str = BRANCH,
+        field: str = ISSUE_FIELD_ID,
+        *,
+        read_query: Query | None = None,
+        write_operations: BoardGraphQLWrites | None = None,
+    ) -> None:
+        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
+            raise ValueError("Expected a GitHub repository as OWNER/REPO")
+        if not ref.startswith("refs/heads/") or ref == "refs/heads/":
+            raise ValueError("Expected a planning branch ref")
+        self.repository = repository
+        self.ref = ref
+        self.field = field
+        self.last_write = None
+        self._read_client: GhTransport | None = None
+        self._write_client = write_operations
+        self.reads = BoardGraphQLReads(
+            self.repository, self._read_graphql if read_query is None else read_query
+        )
+
+    def _read_graphql(
+        self, query: str, variables: dict[str, object]
+    ) -> dict[str, object]:
+        if self._read_client is None:
+            self._read_client = GhTransport.from_cli(self.repository)
+        return self._read_client.graphql(query, variables)
+
+    @property
+    def writes(self) -> BoardGraphQLWrites:
+        if self._write_client is None:
+            self._write_client = BoardGraphQLWrites.from_cli(self.repository)
+        return self._write_client
+
+    def branch_head(self) -> str:
+        return self.reads.branch_head(self.ref)
+
+    def issues(self, required: set[int]) -> dict[int, Issue]:
+        nodes = self.reads.issue_rows()
+        result = {}
+        for issue in nodes:
+            number = issue["number"]
+            if number not in required:
+                continue
+            incomplete = f"Incomplete state or issue field read for #{number}"
+            try:
+                node_id, state = issue["id"], issue["state"]
+                field_values = issue["issueFieldValues"]
+                rows = field_values["nodes"]
+                if (
+                    not isinstance(node_id, str)
+                    or not node_id.strip()
+                    or state not in ("OPEN", "CLOSED")
+                    or field_values["pageInfo"]["hasNextPage"] is not False
+                    or not isinstance(rows, list)
+                ):
+                    raise RuntimeError(incomplete)
+                values = [
+                    field["value"]
+                    for field in rows
+                    if (field.get("field") or {}).get("id") == self.field
+                ]
+            except (KeyError, TypeError, AttributeError) as error:
+                raise RuntimeError(incomplete) from error
+            if any(not isinstance(value, str) for value in values):
+                raise RuntimeError(incomplete)
+            if len(values) > 1:
+                raise RuntimeError(f"Ambiguous Blocked-By field on #{number}")
+            result[number] = Issue(node_id, state == "OPEN", next(iter(values), None))
+        if missing := required - result.keys():
+            raise RuntimeError(
+                f"GitHub did not return planning issues {sorted(missing)}"
+            )
+        return result
+
+    def commit_files(self, head: str, files: dict[str, str], message: str) -> str:
+        return self.writes.commit_files(self.ref, head, files, message).oid
+
+    def commit_snapshot(self, head: str, content: str) -> str:
+        return self.commit_files(
+            head,
+            {PROJECTION: content},
+            "chore: reconcile the Blocked-By board projection",
+        )
+
+    def pace_write(self) -> None:
+        if self.last_write is not None:
+            time.sleep(max(0, 1.05 - (time.monotonic() - self.last_write)))
+        self.last_write = time.monotonic()
+
+    def write_blockers(self, issue: str, text: str | None) -> None:
+        self.pace_write()
+        try:
+            if text is None:
+                self.writes.clear_field(issue, self.field)
+            else:
+                self.writes.set_field(issue, self.field, text)
+        except MutationMismatch:
+            self.last_write = time.monotonic()
+            raise
+        self.last_write = time.monotonic()
+
+
+def projection_text(desired: dict[int, tuple[int, ...]]) -> str:
+    return (
+        json.dumps(
+            {"schema": "aitm.board-blocked-by/v1", "blocked_by": desired}, indent=2
+        )
+        + "\n"
+    )
+
+
+def publish(
+    github: GitHub,
+    head: str,
+    prior: str | None,
+    issues: dict[int, Issue],
+    desired: dict[int, tuple[int, ...]],
+    *,
+    apply: bool,
+    managed: str = "",
+) -> None:
+    frozen = set()
+    projected = dict(desired)
+    if managed:
+        values = managed.split(",")
+        if not all(re.fullmatch("[1-9][0-9]*", v) for v in values) or len(
+            set(values)
+        ) != len(values):
+            raise ValueError("Invalid managed story set")
+        frozen = {int(v) for v in values}
+        if not frozen <= desired.keys() or not prior:
+            raise ValueError("Unknown managed story or previous projection")
+        document = json.loads(prior)
+        old = document["blocked_by"]
+        if document.get("schema") != "aitm.board-blocked-by/v1" or not isinstance(
+            old, dict
+        ):
+            raise ValueError("Invalid previous projection")
+        for n in frozen:
+            previous = old.get(str(n))
+            if not isinstance(previous, list) or any(
+                type(v) is not int or v <= 0 for v in previous
+            ):
+                raise ValueError("Unresolved managed projection")
+            projected[n] = tuple(previous)
+            print(
+                f"Managed #{n}: observing only. Computed {desired[n]}, retained {previous}, field {issues[n].value!r}."
+            )
+    snapshot = projection_text(projected)
+    changes = {}
+    for number, blockers in desired.items():
+        text = ", ".join(f"#{blocker}" for blocker in blockers) or None
+        if number not in frozen and text != issues[number].value:
+            changes[number] = text
+    print(
+        f"Checked {len(desired)} issues; {len(changes)} board changes; planning projection {'differs' if snapshot != prior else 'matches'}.",
+        flush=True,
+    )
+    if not apply:
+        if changes:
+            print(f"Board differences: {changes}")
+        return
+    if github.branch_head() != head:
+        raise RuntimeError(
+            "Planning changed during reconciliation; run against the new head"
+        )
+    if snapshot != prior:
+        published = github.commit_snapshot(head, snapshot)
+        print(f"Published planning projection at {published}", flush=True)
+    for number, text in changes.items():
+        github.write_blockers(issues[number].node_id, text)
+    print(f"Verified {len(changes)} Blocked-By issue field writes.", flush=True)
+
+
+def main() -> int:
+    parser = argparse.ArgumentParser(description=__doc__)
+    parser.add_argument(
+        "--apply", action="store_true", help="Publish to planning and update GitHub"
+    )
+    args = parser.parse_args()
+    os.environ["GH_PROMPT_DISABLED"] = "1"
+    try:
+        head, stories, prior = read_planning()
+        github = GitHub()
+        issues = github.issues(set(stories))
+        desired = project(
+            stories, {number for number, issue in issues.items() if issue.open}
+        )
+        publish(
+            github,
+            head,
+            prior,
+            issues,
+            desired,
+            apply=args.apply,
+            managed=os.environ.get("AITM_MANAGED_BLOCKERS", ""),
+        )
+    except (
+        RuntimeError,
+        ValueError,
+        KeyError,
+        TypeError,
+        subprocess.TimeoutExpired,
+    ) as exc:
+        print(f"Blocked-By reconciliation failed: {exc}", file=sys.stderr)
+        return 1
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
END-PART-1-cefec159c90944f6863cea0654e8423705509b17
