Formal independent direct Grok 4.7 High source XPR of disconnected #1457 simulated PR 910002, story 900002. Codex author and responder. Round 1 of 20. No tools, delegation, external access or implementation. Review the complete exact fixture patch. ACCEPT or REVISE naming head cefec159c90944f6863cea0654e8423705509b17 AND tree ca30dd85a8b796c60bd77e8e55ececf5e5e49d4d against baseline 8620726aa297177c963ebdc5da6d9f9e75466b2d. Confirm final sentinel. Findings with IDs and actionable reasons or explicitly none. Under 320 words. No advisory or truncated review credit.
The owner commissioned this feature only inside the isolated fixture. No change to live/product code. The baseline is an empty synthetic profile. Unmodified dependencies, tests, and preexisting configuration constants in those imports are verbatim local copies of existing trunk files required to run the existing tool. No distribution or live capability is proposed. Focus on the preview delta, exact tests, no writes and scope. Unchanged signatures and current exit and output behavior for default normal invocations. Check both directions of relationships touching the requested number.
# #1457 · Fixture-only Blocked-By implementation

The owner now commissions the previously conditional child checklist in the disconnected fixture only. Preserve its exact structured plan, story scope and configured policy. No edit to product or real project. Direct Grok XPR receives publishable text only. Retain scoped evidence locally on planning. No remote access by the fixture, no hosted services and no new backlog work.

Resume both simulated subjects at Dev through the original installed route. Recreate that point from the existing isolated Plan checkpoint with fresh keys and bindings to avoid copying machine-specific authority. Keep prior claims and case history. Use file Git and the independent signed reader with simulated provider transport under denied network. The baseline is a deliberately empty profile, so vendor only the pinned board-sync comparison code and its local import dependencies into the fixture child branch alongside a dependency-free test runner. No user configuration defaults are being shipped or activated.

For --check --details single N, retain the normal summary and report native relationship additions and removals separately from the already computed sets, sorted numerically by prerequisite and then dependent. Show both endpoints, since the existing single command includes either direction. Give each empty group an explicit marker. Reject any other details use before accessing a provider. No new write paths or comparison behavior. Use only isolated fake reads and write spies.

Keep installed review and terminal gates. Require a real retained test capture from the fixture and a separate verified test of the exact candidate merge tree, with independent direct Grok 4.7 High review of the fixture head, tree and patch. Any simulated PR, CI, merge or project effects are local-only. Advance through configured edges only with current evidence. Keep every terminal check, independent reconciliation after dropped replies, child-before-parent completion and evidence of costs and scope. Record a reproducible hold instead of inventing any required resource or result. Reserve review time within the cumulative ten-hour budget.
---
{"schema":"aitm.doc/v1","role":"plan","story":900002,"title":"Preview exact blocker additions and removals","source":"source:8620726aa297177c963ebdc5da6d9f9e75466b2d:912c695cff46be025030f2709c26340e53cd5d58"}
---
{"checklist":"Disconnected JIT input for parent 900001 entry first, S, 3.5 hours, P1. The source is a synthetic profile snapshot. No implementation, real repository change or feature budget is authorized. The following describes the work if separately commissioned.\n\n1. Add failing isolated board-sync tests. Fake issue reads. Spy on all planning, board and relationship writes. Exercise only additions, only removals, mixed changes with unsorted IDs, and no changes. Capture existing default output byte for byte and existing check exit codes for changes and no changes. Cover missing --check, missing issue and multiple issues.\n2. In tools/board_sync/local_sync.py validate --details before comparison or sync. Require --check and exactly one issue. Invalid requests exit unsuccessfully with no comparison output, sync or write. For valid requests render the already-computed adding and removing sets in separate groups at the existing check return. Sort prerequisite numbers numerically ascending within each group. Use an explicit empty marker for each empty group.\n3. Run the focused board-sync suite. Require both groups and correct ordering, unchanged default bytes and exit behavior, zero writes for all previews and invalid requests, and unchanged normal sync behavior under fakes. Leave comparison, repair and sync logic alone. Retain outputs and spy counts for review. Only actual verified delivery could satisfy the parent's completion condition.","coverage":[".aitm/stories/9000/900002/plan/current.md","tools/board_sync","tests","aitm-workflow.toml","aitm.user.toml"],"entry":{"descriptor":{"actor":"Operator","scope":"Read-only opt-in details for one issue. No change to default output or writes.","so_that":"I can verify a sync before applying it","title":"Preview exact blocker additions and removals","want":"see exactly which prerequisites would change"},"design_digest":"e3c6ac18ab06c934b47adac9f671b7cc6478d11eac47497fb053c5dd36e2f98d","entry_digest":"0085b254f2b11162ed097d298c1f18c88991462739c9696d1cd4030792491b0a","entry_key":"first","kind":"plan-entry","parent":900001,"plan_digest":"9dd4916ca890ee52c1ae6f0b18a38ed18c9860bee34f6b3998e095918d12a0db"},"parent_generation":1,"proposed":{"acceptance_criteria":["Show additions and removals separately with ascending prerequisite numbers in each group","Show an explicit empty marker on either or both sides","Preserve byte-for-byte default output","Preserve sync behavior and existing exit behavior","Require --details with --check and exactly one issue. Invalid use must exit unsuccessfully before comparison output, sync or any write","Zero planning, board or relationship writes for every preview"],"agent_hours":3.5,"deliverable":"Opt-in single-issue check output and tests","dependencies":[],"description":{"actor":"Operator","scope":"Read-only opt-in details for one issue. No change to default output or writes.","so_that":"I can verify a sync before applying it","title":"Preview exact blocker additions and removals","want":"see exactly which prerequisites would change"},"kind":"story","priority":"P1","size":"S","verification":"Isolated board-sync tests with fake issue reads and spies on every planning, board and relationship write covering add, remove, mixed, no change, default output and invalid combinations"}}
d658a079dbe2d5dafe75c46ec09ae242acda0688ce1a184f6dc63f4f9ac33a50  tools/board_sync/blocked_by.py
0d79953f70dad8f2f9d1c176a34a8eb15ec1b73355eac64e847c1fdd88a0d3dd  tools/board_sync/local_sync.py
9a0226e3f86ae25844581b1e55c02670250feba1446579d513c65b1a1242cfde  tools/board_sync/graphql_reads.py
0b3e611b36a3e7a36854541c7a6ef489b1dfe4306d71e1289bd877fd43a3f484  tools/board_sync/graphql_writes.py
4d31c98815c8fa225cbaab9be86cd2696420801932f6d07bf3b03aae3cc995c8  tools/board_sync/tests/test_local_sync.py
d2b7ecef502e726dd2ee76bf7a04bc53082568154141ea57d98dcb33f16b2df6  tools/ci/github_transport.py
622a4f5e940f0d9da168abcfb9f068856dab7dc5796b6e67b032e272867b1b39  tools/ci/path_map.py
--- a/tools/board_sync/local_sync.py
+++ b/tools/board_sync/local_sync.py
@@ -209,7 +209,10 @@
     edit: Edge | None = None,
     add: bool = False,
     check: bool = False,
+    details: bool = False,
 ) -> dict[int, tuple[int, ...]]:
+    if details and (not check or mode != "single" or issue is None or edit is not None):
+        raise ValueError("Details require a read-only single-issue check")
     head, files = board.read_planning_files(remote, github.ref, (BASELINE,))
     paths = board.story_paths(files)
     stories = {
@@ -270,6 +273,11 @@
         file=sys.stderr,
     )
     if check:
+        if details:
+            for label, edges in (("Add", adding), ("Remove", removing)):
+                ordered = sorted(edges, key=lambda edge: (edge[1], edge[0]))
+                changes = ", ".join(f"#{b} blocks #{d}" for d, b in ordered)
+                print(f"{label}: {changes or '(none)'}")
         return desired
     if github.branch_head() != head:
         raise RuntimeError(
@@ -351,6 +359,11 @@
     parser.add_argument(
         "--check", action="store_true", help="Calculate changes without writing"
     )
+    parser.add_argument(
+        "--details",
+        action="store_true",
+        help="Show relationship changes with --check single ISSUE",
+    )
     commands = parser.add_subparsers(dest="command", required=True)
     single = commands.add_parser(
         "single", help="Sync all relationships touching one issue"
@@ -368,12 +381,18 @@
         edit.add_argument("issue", type=issue_number)
         edit.add_argument("blocker", type=issue_number)
     args = parser.parse_args()
+    if args.details and (not args.check or args.command != "single"):
+        parser.error("--details requires --check single ISSUE")
     os.environ["GH_PROMPT_DISABLED"] = "1"
     try:
         github = GitHub(
             args.repository, f"refs/heads/{args.planning_branch}", args.field_id
         )
-        if args.command in {"add", "remove"}:
+        if args.details:
+            run_once(
+                github, args.remote, "single", args.issue, check=True, details=True
+            )
+        elif args.command in {"add", "remove"}:
             run(
                 github,
                 args.remote,
{"base": "8620726aa297177c963ebdc5da6d9f9e75466b2d", "code": 0, "head": "cefec159c90944f6863cea0654e8423705509b17", "pr": 910002, "simulated": true, "stderr": "acbc01e0c3c60a972c6d7fe817192d0fce97c30a368585eeeb0dfec09ff34ffe", "stdout": "3f0fed0b66fdbee2b75016fb9b89e0bfb85bfcd172af52cefae20a37ab332893", "story": 900002, "tested": "27f28f339fc1ca0fab6d45d7536575f4e08b23f9", "tree": "ca30dd85a8b796c60bd77e8e55ececf5e5e49d4d"}Blocked-By fixture checks: 19 run, 0 skipped
test_details (test_details.Preview.test_details) ... ok
test_invalid (test_details.Preview.test_invalid) ... ok
test_normal_output (test_details.Preview.test_normal_output) ... ok
test_normal_sync (test_details.Preview.test_normal_sync) ... ok
test_baseline_requires_agreement_to_bootstrap (test_local_sync.FileTests.test_baseline_requires_agreement_to_bootstrap) ... ok
test_planning_first_edit_repairs_reverse_index (test_local_sync.FileTests.test_planning_first_edit_repairs_reverse_index) ... ok
test_updates_only_frontmatter_and_preserves_body_bytes (test_local_sync.FileTests.test_updates_only_frontmatter_and_preserves_body_bytes) ... ok
test_baseline_rejects_invalid_schema_edges_and_duplicates (test_local_sync.LocalRefusalTests.test_baseline_rejects_invalid_schema_edges_and_duplicates) ... ok
test_check_projects_added_and_removed_relationships_without_mutation (test_local_sync.LocalRefusalTests.test_check_projects_added_and_removed_relationships_without_mutation) ... Blocked-By single: 0 relationship removals, 1 additions, 4 planning files, 1 board fields.
Blocked-By single: 1 relationship removals, 0 additions, 4 planning files, 0 board fields.
ok
test_cli_parses_edit_and_prints_read_only_backlog (test_local_sync.LocalRefusalTests.test_cli_parses_edit_and_prints_read_only_backlog) ... ok
test_cli_returns_failure_when_sync_is_refused (test_local_sync.LocalRefusalTests.test_cli_returns_failure_when_sync_is_refused) ... ok
test_existing_declarations_reject_duplicate_keys_and_invalid_indexes (test_local_sync.LocalRefusalTests.test_existing_declarations_reject_duplicate_keys_and_invalid_indexes) ... ok
test_single_scope_and_unknown_blockers_fail_before_writes (test_local_sync.LocalRefusalTests.test_single_scope_and_unknown_blockers_fail_before_writes) ... ok
test_dependency_readback_mismatch_stops_planning_publication (test_local_sync.PublicationTests.test_dependency_readback_mismatch_stops_planning_publication) ... Blocked-By open: 0 relationship removals, 1 additions, 3 planning files, 1 board fields.
ok
test_existing_readback_reconciles_only_a_matching_field_after_refusal (test_local_sync.PublicationTests.test_existing_readback_reconciles_only_a_matching_field_after_refusal) ... Blocked-By open: 0 relationship removals, 0 additions, 1 planning files, 1 board fields.
Blocked-By open: 0 relationship removals, 0 additions, 1 planning files, 1 board fields.
ok
test_reconciles_again_after_a_concurrent_close_overlaps_board_write (test_local_sync.PublicationTests.test_reconciles_again_after_a_concurrent_close_overlaps_board_write) ... Blocked-By open: 0 relationship removals, 0 additions, 1 planning files, 1 board fields.
Planning advanced during projection. Reconciling once from fresh data.
Blocked-By open: 0 relationship removals, 0 additions, 0 planning files, 1 board fields.
ok
test_replays_and_disjoint_changes_preserve_prior_result (test_local_sync.ScopeTests.test_replays_and_disjoint_changes_preserve_prior_result) ... ok
test_single_includes_both_directions_while_batches_use_dependent_state (test_local_sync.ScopeTests.test_single_includes_both_directions_while_batches_use_dependent_state) ... ok
test_unselected_drift_is_not_propagated (test_local_sync.ScopeTests.test_unselected_drift_is_not_propagated) ... ok

----------------------------------------------------------------------
Ran 19 tests in 0.020s

OK
{
  "source": {
    "commit": "cefec159c90944f6863cea0654e8423705509b17",
    "tree": "ca30dd85a8b796c60bd77e8e55ececf5e5e49d4d"
  },
  "capture_manifest": "f0113c1a0e2b586d70c1918fc6127938733a44afb1ff927948c78d64dbcd1b53",
  "result": "passed",
  "proven_assurance": "captured-export",
  "exit_code": 0,
  "policy_digest": "796c185edae3abc6d71de5fe73b16d5ed32879789e9017a7f9b0a49d75e99a36"
}
Full diff follows.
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
diff --git a/tools/board_sync/graphql_reads.py b/tools/board_sync/graphql_reads.py
new file mode 100644
index 0000000000000000000000000000000000000000..596d029aeb3f85558479b2a028d82a8175ca0d83
--- /dev/null
+++ b/tools/board_sync/graphql_reads.py
@@ -0,0 +1,185 @@
+"""Read current board coordinates through typed GitHub GraphQL operations."""
+
+import re
+from collections.abc import Callable
+from dataclasses import dataclass
+from time import monotonic
+
+Query = Callable[[str, dict[str, object]], dict[str, object]]
+
+ISSUES = """
+query($endCursor: String, $owner: String!, $name: String!) {
+  repository(owner: $owner, name: $name) {
+    issues(first: 75, after: $endCursor) {
+      totalCount
+      pageInfo { endCursor hasNextPage }
+      nodes {
+        id number state
+        issueFieldValues(first: 50) {
+          pageInfo { hasNextPage }
+          nodes {
+            ... on IssueFieldTextValue {
+              value
+              field { ... on IssueFieldText { id } }
+            }
+          }
+        }
+      }
+    }
+  }
+}
+"""
+HEAD = """
+query($owner: String!, $name: String!, $ref: String!) {
+  repository(owner: $owner, name: $name) {
+    ref(qualifiedName: $ref) { target { oid } }
+  }
+}
+"""
+RELATIONSHIPS = (
+    """
+query($endCursor: String, $owner: String!, $name: String!) {
+  repository(owner: $owner, name: $name) {
+    issues(first: 40, after: $endCursor) {
+      totalCount pageInfo { endCursor hasNextPage }
+      nodes {
+        number
+        blockedBy(first: 40) { """
+    + """
+          totalCount pageInfo { endCursor hasNextPage }
+          nodes { number repository { nameWithOwner } }
+        }
+      }
+    }
+  }
+}
+"""
+)
+MORE = """
+query($issue: ID!, $after: String!) {
+  node(id: $issue) {
+    ... on Issue {
+      id
+      blockedBy(first: 100, after: $after) {
+        totalCount pageInfo { endCursor hasNextPage }
+        nodes { number repository { nameWithOwner } }
+      }
+    }
+  }
+}
+"""
+
+
+class GraphQLReadError(RuntimeError):
+    """GitHub omitted or changed required board read evidence."""
+
+
+@dataclass(frozen=True, slots=True)
+class _Page:
+    nodes: tuple[dict, ...]
+    total: int
+    cursor: str | None
+
+    @classmethod
+    def parse(cls, connection):
+        if not isinstance(connection, dict):
+            raise ValueError
+        nodes = connection.get("nodes")
+        total = connection.get("totalCount")
+        info = connection.get("pageInfo")
+        if (
+            not isinstance(nodes, list)
+            or not isinstance(info, dict)
+            or type(info.get("hasNextPage")) is not bool
+            or type(total) is not int
+            or total < len(nodes)
+            or any(
+                not isinstance(node, dict)
+                or type(node.get("number")) is not int
+                or node["number"] <= 0
+                for node in nodes
+            )
+        ):
+            raise ValueError
+        cursor = info.get("endCursor") if info["hasNextPage"] else None
+        if info["hasNextPage"] and (not isinstance(cursor, str) or not cursor):
+            raise ValueError
+        return cls(tuple(nodes), total, cursor)
+
+
+class BoardGraphQLReads:
+    """Own exact board query shapes, cursor movement and completeness checks."""
+
+    def __init__(self, repository: str, query: Query):
+        owner, name = repository.split("/")
+        self._repository = {"owner": owner, "name": name}
+        self._query = query
+
+    def branch_head(self, ref: str) -> str:
+        try:
+            response = self._query(HEAD, {**self._repository, "ref": ref})
+            oid = response["repository"]["ref"]["target"]["oid"]
+            if isinstance(oid, str) and re.fullmatch(r"[0-9a-f]{40}", oid):
+                return oid
+        except (KeyError, TypeError):
+            pass
+        raise GraphQLReadError("GitHub returned no exact ref target")
+
+    def issue_rows(self) -> tuple[dict, ...]:
+        return self._issue_pages(ISSUES, "issue list")
+
+    def relationship_rows(self) -> tuple[dict, ...]:
+        return self._issue_pages(RELATIONSHIPS, "relationship scan")
+
+    def _issue_pages(self, operation: str, label: str) -> tuple[dict, ...]:
+        def read(cursor):
+            response = self._query(operation, {**self._repository, "endCursor": cursor})
+            return response["repository"]["issues"]
+
+        deadline = monotonic() + 120
+        try:
+            return self._collect(read(None), read, deadline)
+        except (KeyError, TypeError, ValueError) as error:
+            raise GraphQLReadError(f"GitHub returned an incomplete {label}") from error
+
+    def dependency_rows(self, issue: str, first: dict) -> tuple[dict, ...]:
+        def read(cursor):
+            node = self._query(MORE, {"issue": issue, "after": cursor})["node"]
+            if node["id"] != issue:
+                raise ValueError
+            return node["blockedBy"]
+
+        try:
+            return self._collect(first, read, monotonic() + 120)
+        except (KeyError, TypeError, ValueError) as error:
+            raise GraphQLReadError(
+                "GitHub returned incomplete nested relationship data"
+            ) from error
+
+    @staticmethod
+    def _collect(first, read, deadline: float) -> tuple[dict, ...]:
+        page = _Page.parse(first)
+        total = page.total
+        nodes = []
+        cursors = set()
+        for page_number in range(1, 101):
+            nodes.extend(page.nodes)
+            if page.total != total or len(nodes) > total or monotonic() >= deadline:
+                raise ValueError
+            if page.cursor is None:
+                if (
+                    total != len(nodes)
+                    or len({node["number"] for node in nodes}) != total
+                ):
+                    raise ValueError
+                return tuple(nodes)
+            if (
+                page_number == 100
+                or page.cursor in cursors
+                or not page.nodes
+                or len(nodes) == total
+            ):
+                raise ValueError
+            cursors.add(page.cursor)
+            page = _Page.parse(read(page.cursor))
+        raise ValueError
diff --git a/tools/board_sync/graphql_writes.py b/tools/board_sync/graphql_writes.py
new file mode 100644
index 0000000000000000000000000000000000000000..7d40971777eb99877f5f219e2b32d7d9059afc1e
--- /dev/null
+++ b/tools/board_sync/graphql_writes.py
@@ -0,0 +1,225 @@
+"""Bounded, named GraphQL mutations for the planning branch and issue board."""
+
+import base64
+import json
+import re
+from collections.abc import Mapping
+from dataclasses import dataclass
+from pathlib import Path
+from time import monotonic
+
+from tools.ci.github_transport import GhTransport, Runner, _json, run_bounded
+
+COMMIT = """
+mutation($input: CreateCommitOnBranchInput!) {
+  createCommitOnBranch(input: $input) { commit { oid } }
+}
+"""
+SET_FIELD = """
+mutation($issue: ID!, $field: ID!, $text: String!) {
+  setIssueFieldValue(input: {
+    issueId: $issue, issueFields: [{fieldId: $field, textValue: $text}]
+  }) {
+    issue { id }
+    issueFieldValues {
+      ... on IssueFieldTextValue { value field { ... on IssueFieldText { id } } }
+    }
+  }
+}
+"""
+CLEAR_FIELD = """
+mutation($issue: ID!, $field: ID!) {
+  deleteIssueFieldValue(input: {issueId: $issue, fieldId: $field}) {
+    issue { id }
+    success
+  }
+}
+"""
+
+
+ADD = """
+mutation($issue: ID!, $blocker: ID!) {
+  addBlockedBy(input: {issueId: $issue, blockingIssueId: $blocker}) {
+    issue { id } blockingIssue { id }
+  }
+}
+"""
+REMOVE = ADD.replace("addBlockedBy", "removeBlockedBy")
+
+
+class GraphQLMutationError(RuntimeError):
+    """A response could not confirm the requested GitHub mutation."""
+
+
+class MutationMismatch(GraphQLMutationError):
+    """The provider response did not match the requested coordinates or value."""
+
+
+class StalePlanningHead(GraphQLMutationError):
+    """GitHub refused the expected-head precondition before committing."""
+
+
+@dataclass(frozen=True, slots=True)
+class CommitReceipt:
+    oid: str
+
+
+@dataclass(frozen=True, slots=True)
+class FieldReceipt:
+    issue: str
+    field: str
+    text: str | None
+
+
+@dataclass(frozen=True, slots=True)
+class DependencyReceipt:
+    issue: str
+    blocker: str
+    added: bool
+
+
+class BoardGraphQLWrites(GhTransport):
+    """Own the exact Board mutations and confirmation of their returned results."""
+
+    def __init__(
+        self,
+        executable: str | Path,
+        repository: str,
+        token: str,
+        *,
+        runner: Runner = run_bounded,
+        max_bytes: int = 16 * 1024 * 1024,
+        timeout: float = 120,
+    ):
+        super().__init__(
+            executable,
+            repository,
+            token,
+            runner=runner,
+            max_bytes=max_bytes,
+            timeout=timeout,
+        )
+
+    def _mutation(
+        self, query: str, variables: Mapping[str, object], operation: str
+    ) -> dict[str, object]:
+        payload = json.dumps(
+            {"query": query, "variables": dict(variables)}, allow_nan=False
+        )
+        # gh emits the structured GraphQL body before exiting with status 1.
+        response, _ = self._request(
+            "POST",
+            "graphql",
+            monotonic() + self._timeout,
+            self._max_bytes,
+            payload.encode(),
+            parse_graphql_errors=True,
+        )
+        document = _json(response.body)
+        if not isinstance(document, dict):
+            raise GraphQLMutationError(
+                "GitHub returned an invalid GraphQL mutation response"
+            )
+        data, errors = document.get("data"), document.get("errors", [])
+        if response.returncode or errors != []:
+            if (
+                operation == "createCommitOnBranch"
+                and (data is None or data == {operation: None})
+                and isinstance(errors, list)
+                and errors
+                and all(
+                    isinstance(error, dict)
+                    and error.get("type") == "STALE_DATA"
+                    and error.get("path") == [operation]
+                    for error in errors
+                )
+            ):
+                raise StalePlanningHead(
+                    "Planning changed since the expected commit head"
+                )
+            raise GraphQLMutationError("GitHub returned a GraphQL mutation error")
+        result = data.get(operation) if isinstance(data, dict) else None
+        if not isinstance(result, dict):
+            raise MutationMismatch(f"GitHub did not confirm {operation}")
+        return result
+
+    def commit_files(
+        self, ref: str, expected_head: str, files: Mapping[str, str], message: str
+    ) -> CommitReceipt:
+        if not ref.startswith("refs/heads/") or ref == "refs/heads/":
+            raise ValueError("Expected a planning branch ref")
+        if not re.fullmatch(r"[0-9a-f]{40}", expected_head):
+            raise ValueError("Expected an exact planning head object ID")
+        payload = {
+            "branch": {
+                "repositoryNameWithOwner": self._repository,
+                "branchName": ref.removeprefix("refs/heads/"),
+            },
+            "expectedHeadOid": expected_head,
+            "message": {"headline": message},
+            "fileChanges": {
+                "additions": [
+                    {
+                        "path": path,
+                        "contents": base64.b64encode(content.encode()).decode(),
+                    }
+                    for path, content in sorted(files.items())
+                ]
+            },
+        }
+        result = self._mutation(COMMIT, {"input": payload}, "createCommitOnBranch")
+        commit = result.get("commit")
+        oid = commit.get("oid") if isinstance(commit, dict) else None
+        if not isinstance(oid, str) or not re.fullmatch(r"[0-9a-f]{40}", oid):
+            raise MutationMismatch("GitHub did not return an exact planning commit")
+        return CommitReceipt(oid)
+
+    def set_field(self, issue: str, field: str, text: str) -> FieldReceipt:
+        result = self._mutation(
+            SET_FIELD,
+            {"issue": issue, "field": field, "text": text},
+            "setIssueFieldValue",
+        )
+        values = result.get("issueFieldValues")
+        matches = (
+            [
+                value
+                for value in values
+                if isinstance(value, dict) and value.get("field") == {"id": field}
+            ]
+            if isinstance(values, list)
+            else []
+        )
+        if result.get("issue") != {"id": issue} or matches != [
+            {"value": text, "field": {"id": field}}
+        ]:
+            raise MutationMismatch(
+                f"GitHub did not confirm the Blocked-By update for {issue}"
+            )
+        return FieldReceipt(issue, field, text)
+
+    def clear_field(self, issue: str, field: str) -> FieldReceipt:
+        result = self._mutation(
+            CLEAR_FIELD, {"issue": issue, "field": field}, "deleteIssueFieldValue"
+        )
+        if result.get("issue") != {"id": issue} or result.get("success") is not True:
+            raise MutationMismatch(
+                f"GitHub did not confirm the Blocked-By update for {issue}"
+            )
+        return FieldReceipt(issue, field, None)
+
+    def add_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
+        return self._dependency(ADD, "addBlockedBy", issue, blocker, added=True)
+
+    def remove_dependency(self, issue: str, blocker: str) -> DependencyReceipt:
+        return self._dependency(REMOVE, "removeBlockedBy", issue, blocker, added=False)
+
+    def _dependency(
+        self, query: str, operation: str, issue: str, blocker: str, *, added: bool
+    ) -> DependencyReceipt:
+        result = self._mutation(query, {"issue": issue, "blocker": blocker}, operation)
+        if result != {"issue": {"id": issue}, "blockingIssue": {"id": blocker}}:
+            raise MutationMismatch(
+                f"GitHub did not confirm the relationship change for {issue}"
+            )
+        return DependencyReceipt(issue, blocker, added)
diff --git a/tools/board_sync/local_sync.py b/tools/board_sync/local_sync.py
new file mode 100644
index 0000000000000000000000000000000000000000..0d8878d867e836df93c0a7d5d7b9dadc7a1784c7
--- /dev/null
+++ b/tools/board_sync/local_sync.py
@@ -0,0 +1,430 @@
+"""Sync AITM dependency declarations and the Blocked-By field on demand."""
+
+import argparse
+import json
+import os
+import re
+import subprocess
+import sys
+from dataclasses import replace
+
+from tools.board_sync import blocked_by as board
+
+BASELINE = ".aitm/board/dependency-baseline.json"
+SCHEMA = "aitm.dependency-baseline/v1"
+Edge = tuple[int, int]
+
+
+class GitHub(board.GitHub):
+    def relationships(self, issues: dict[int, board.Issue]) -> set[Edge]:
+        nodes = self.reads.relationship_rows()
+        if issues.keys() - {node["number"] for node in nodes}:
+            raise RuntimeError("Incomplete GitHub relationship scan")
+        edges = set()
+        for node in nodes:
+            number = node["number"]
+            if number not in issues:
+                continue
+            dependencies = self.reads.dependency_rows(
+                issues[number].node_id, node["blockedBy"]
+            )
+            distinct = {item["number"] for item in dependencies}
+            if (
+                any(
+                    item["repository"]["nameWithOwner"].lower()
+                    != self.repository.lower()
+                    for item in dependencies
+                )
+                or distinct - issues.keys()
+            ):
+                raise RuntimeError(
+                    f"#{number} has incomplete or out-of-scope relationship data"
+                )
+            edges.update((number, blocker) for blocker in distinct)
+        return edges
+
+    def change_relationship(self, issue: str, blocker: str, *, add: bool) -> None:
+        self.pace_write()
+        if add:
+            self.writes.add_dependency(issue, blocker)
+        else:
+            self.writes.remove_dependency(issue, blocker)
+
+
+def in_scope(
+    mode: str, issue: int | None, edge: Edge, states: dict[int, board.Issue]
+) -> bool:
+    if mode == "single":
+        return issue in edge
+    return states[edge[0]].open == (mode == "open")
+
+
+def valid_edges(edges: set[Edge], stories: dict[int, board.Story]) -> None:
+    if any(
+        dependent not in stories or blocker not in stories
+        for dependent, blocker in edges
+    ):
+        raise ValueError("A dependency refers to a missing planning story")
+
+
+def read_baseline(
+    text: str | None, planning: set[Edge], github: set[Edge]
+) -> set[Edge]:
+    if text is None:
+        if planning != github:
+            raise ValueError(
+                "The dependency baseline is missing and planning and GitHub disagree. Resolve the initial declarations before bootstrapping."
+            )
+        return set(planning)
+    payload = json.loads(text)
+    if payload["schema"] != SCHEMA or not isinstance(payload["edges"], list):
+        raise ValueError("Invalid dependency baseline")
+    edges = payload["edges"]
+    if any(
+        not isinstance(edge, list)
+        or len(edge) != 2
+        or any(type(n) is not int or n <= 0 for n in edge)
+        for edge in edges
+    ):
+        raise ValueError("Invalid edge in the dependency baseline")
+    result = {tuple(edge) for edge in edges}
+    if len(result) != len(edges):
+        raise ValueError("Duplicate edge in the dependency baseline")
+    return result
+
+
+def reconcile(
+    baseline: set[Edge],
+    planning: set[Edge],
+    github: set[Edge],
+    mode: str,
+    issue: int | None,
+    issues: dict[int, board.Issue],
+) -> set[Edge]:
+    result = set(baseline)
+    for edge in planning | github | baseline:
+        if not in_scope(mode, issue, edge, issues):
+            continue
+        # A change from either side wins over the previously matched value.
+        if (
+            edge in planning
+            and edge in github
+            or edge not in baseline
+            and edge in planning | github
+        ):
+            result.add(edge)
+        else:
+            result.discard(edge)
+    return result
+
+
+def update_index(
+    text: str, field: str, current: set[int], remove: set[int], add: set[int]
+) -> str:
+    if not remove and not add:
+        return text
+    lines = text.splitlines(keepends=True)
+    end = next(i for i, line in enumerate(lines[1:], 1) if line.rstrip("\r\n") == "---")
+    matches = [i for i in range(1, end) if lines[i].startswith(f"{field}:")]
+    if len(matches) > 1:
+        raise ValueError(f"Duplicate {field} declaration")
+    if matches:
+        existing = json.loads(lines[matches[0]].split(":", 1)[1])
+        if (
+            not isinstance(existing, list)
+            or any(type(n) is not int or n <= 0 for n in existing)
+            or len(existing) != len(set(existing))
+        ):
+            raise ValueError(f"Invalid {field} declaration")
+    else:
+        existing = sorted(current)
+    if matches and set(existing) == (set(existing) - remove) | add:
+        return text
+    updated = [n for n in existing if n not in remove]
+    updated.extend(sorted(add - set(updated)))
+    newline = "\r\n" if lines[0].endswith("\r\n") else "\n"
+    index = matches[0] if matches else end
+    lines[index : index + bool(matches)] = [f"{field}: {json.dumps(updated)}{newline}"]
+    return "".join(lines)
+
+
+def story_changes(
+    paths: dict[int, str],
+    files: dict[str, str],
+    before: set[Edge],
+    after: set[Edge],
+    baseline: set[Edge],
+    agreed: set[Edge],
+) -> dict[str, str]:
+    changes = {}
+    added, removed = after - before, before - after
+    # Repair reciprocals for both imported and already-declared planning edits.
+    reverse_added = (agreed - baseline) | added
+    reverse_removed = (baseline - agreed) | removed
+    touched = {
+        n for edge in added | removed | reverse_added | reverse_removed for n in edge
+    }
+    for number in sorted(touched):
+        path = paths[number]
+        content = files[path]
+        for field, index, inserts, deletes in (
+            ("blocked-by", 0, added, removed),
+            ("blocking", 1, reverse_added, reverse_removed),
+        ):
+            current, to_remove, to_add = (
+                {edge[1 - index] for edge in edges if edge[index] == number}
+                for edges in (before, deletes, inserts)
+            )
+            content = update_index(content, field, current, to_remove, to_add)
+        if content != files[path]:
+            changes[path] = content
+    return changes
+
+
+def project(
+    stories: dict[int, board.Story], edges: set[Edge], issues: dict[int, board.Issue]
+) -> dict[int, tuple[int, ...]]:
+    incoming: dict[int, list[int]] = {number: [] for number in stories}
+    for dependent, blocker in sorted(edges):
+        incoming[dependent].append(blocker)
+    updated = {
+        number: replace(story, blockers=tuple(incoming[number]))
+        for number, story in stories.items()
+    }
+    return board.project(
+        updated, {number for number, issue in issues.items() if issue.open}
+    )
+
+
+class ProjectionDrift(RuntimeError):
+    """An overlapping publication changed the planning head during board writes."""
+
+
+def run_once(
+    github: GitHub,
+    remote: str,
+    mode: str,
+    issue: int | None,
+    *,
+    edit: Edge | None = None,
+    add: bool = False,
+    check: bool = False,
+    details: bool = False,
+) -> dict[int, tuple[int, ...]]:
+    if details and (not check or mode != "single" or issue is None or edit is not None):
+        raise ValueError("Details require a read-only single-issue check")
+    head, files = board.read_planning_files(remote, github.ref, (BASELINE,))
+    paths = board.story_paths(files)
+    stories = {
+        number: board.read_story(files[path], number) for number, path in paths.items()
+    }
+    issues = github.issues(set(stories))
+    if mode == "single" and issue not in issues:
+        raise ValueError(f"#{issue} is outside the planning backlog")
+    planning = {
+        (number, blocker)
+        for number, story in stories.items()
+        for blocker in story.blockers
+    }
+    native = github.relationships(issues)
+    baseline = read_baseline(files.get(BASELINE), planning, native)
+    for edges in (planning, native, baseline):
+        valid_edges(edges, stories)
+
+    agreed = reconcile(baseline, planning, native, mode, issue, issues)
+    if edit is not None:
+        valid_edges({edit}, stories)
+        if add:
+            agreed.add(edit)
+        else:
+            agreed.discard(edit)
+
+    def selected(edge):
+        return in_scope(mode, issue, edge, issues)
+
+    scoped = {edge for edge in agreed if selected(edge)}
+    next_planning = {edge for edge in planning if not selected(edge)} | scoped
+    next_native = {edge for edge in native if not selected(edge)} | scoped
+    # Validate both destination graphs before the first external write.
+    desired = project(stories, next_planning, issues)
+    project(stories, next_native, issues)
+    updates = story_changes(paths, files, planning, next_planning, baseline, agreed)
+    for path, data in (
+        (
+            BASELINE,
+            json.dumps(
+                {"schema": SCHEMA, "edges": sorted(agreed)}, separators=(",", ":")
+            )
+            + "\n",
+        ),
+        (board.PROJECTION, board.projection_text(desired)),
+    ):
+        if data != files.get(path):
+            updates[path] = data
+    board_writes = {}
+    for number, blockers in desired.items():
+        text = ", ".join(f"#{blocker}" for blocker in blockers) or None
+        if text != issues[number].value:
+            board_writes[number] = text
+    removing, adding = native - next_native, next_native - native
+    print(
+        f"Blocked-By {mode}: {len(removing)} relationship removals, {len(adding)} additions, "
+        f"{len(updates)} planning files, {len(board_writes)} board fields.",
+        file=sys.stderr,
+    )
+    if check:
+        if details:
+            for label, edges in (("Add", adding), ("Remove", removing)):
+                ordered = sorted(edges, key=lambda edge: (edge[1], edge[0]))
+                changes = ", ".join(f"#{b} blocks #{d}" for d, b in ordered)
+                print(f"{label}: {changes or '(none)'}")
+        return desired
+    if github.branch_head() != head:
+        raise RuntimeError(
+            "Planning changed during sync. Rerun to reconcile the new state."
+        )
+    for edges, adding_flag in ((removing, False), (adding, True)):
+        for dependent, blocker in sorted(edges):
+            github.change_relationship(
+                issues[dependent].node_id, issues[blocker].node_id, add=adding_flag
+            )
+    if removing or adding or next_planning != planning:
+        current_native = github.relationships(issues)
+        if {edge for edge in current_native if selected(edge)} != scoped:
+            raise RuntimeError(
+                "GitHub relationships changed during sync. Rerun before publishing planning."
+            )
+    if updates:
+        head = github.commit_files(
+            head, updates, "chore: sync AITM dependency declarations and board"
+        )
+    if board_writes and github.branch_head() != head:
+        raise ProjectionDrift("Planning advanced before publishing board fields.")
+    for number, text in board_writes.items():
+        try:
+            github.write_blockers(issues[number].node_id, text)
+        except RuntimeError:
+            # The hosted issue-event workflow may have written the same value.
+            if github.issues({number})[number].value != text:
+                raise
+    if github.branch_head() != head:
+        raise ProjectionDrift("Planning advanced while publishing board fields.")
+    return desired
+
+
+def run(
+    github: GitHub,
+    remote: str,
+    mode: str,
+    issue: int | None,
+    *,
+    edit: Edge | None = None,
+    add: bool = False,
+    check: bool = False,
+) -> dict[int, tuple[int, ...]]:
+    try:
+        return run_once(github, remote, mode, issue, edit=edit, add=add, check=check)
+    except ProjectionDrift:
+        # The relationship and planning edit already landed. Refresh the current
+        # projection without reissuing the original intent over a newer edit.
+        print(
+            "Planning advanced during projection. Reconciling once from fresh data.",
+            file=sys.stderr,
+        )
+        return run_once(github, remote, mode, issue)
+
+
+def issue_number(text: str) -> int:
+    if not re.fullmatch(r"#?[1-9][0-9]*", text):
+        raise argparse.ArgumentTypeError("Expected a positive issue number")
+    return int(text.lstrip("#"))
+
+
+def main() -> int:
+    parser = argparse.ArgumentParser(description=__doc__)
+    parser.add_argument(
+        "--repository",
+        default=board.REPOSITORY,
+        help="GitHub backlog repository (OWNER/REPO)",
+    )
+    parser.add_argument(
+        "--remote", default="origin", help="Git remote containing the planning branch"
+    )
+    parser.add_argument("--planning-branch", default="planning")
+    parser.add_argument(
+        "--field-id",
+        default=board.ISSUE_FIELD_ID,
+        help="GitHub Blocked-By issue-field node ID",
+    )
+    parser.add_argument(
+        "--check", action="store_true", help="Calculate changes without writing"
+    )
+    parser.add_argument(
+        "--details",
+        action="store_true",
+        help="Show relationship changes with --check single ISSUE",
+    )
+    commands = parser.add_subparsers(dest="command", required=True)
+    single = commands.add_parser(
+        "single", help="Sync all relationships touching one issue"
+    )
+    single.add_argument("issue", type=issue_number)
+    commands.add_parser("open", help="Sync relationships for all open issues")
+    commands.add_parser("closed", help="Sync relationships for all closed issues")
+    commands.add_parser(
+        "backlog", help="Sync open issues and print their computed blockers"
+    )
+    for action in ("add", "remove"):
+        edit = commands.add_parser(
+            action, help=f"{action.capitalize()} a blocker and sync the affected issue"
+        )
+        edit.add_argument("issue", type=issue_number)
+        edit.add_argument("blocker", type=issue_number)
+    args = parser.parse_args()
+    if args.details and (not args.check or args.command != "single"):
+        parser.error("--details requires --check single ISSUE")
+    os.environ["GH_PROMPT_DISABLED"] = "1"
+    try:
+        github = GitHub(
+            args.repository, f"refs/heads/{args.planning_branch}", args.field_id
+        )
+        if args.details:
+            run_once(
+                github, args.remote, "single", args.issue, check=True, details=True
+            )
+        elif args.command in {"add", "remove"}:
+            run(
+                github,
+                args.remote,
+                "single",
+                args.issue,
+                edit=(args.issue, args.blocker),
+                add=args.command == "add",
+                check=args.check,
+            )
+        else:
+            mode = "open" if args.command == "backlog" else args.command
+            result = run(
+                github,
+                args.remote,
+                mode,
+                getattr(args, "issue", None),
+                check=args.check,
+            )
+            if args.command == "backlog":
+                print(board.projection_text(result), end="")
+    except (
+        RuntimeError,
+        ValueError,
+        KeyError,
+        TypeError,
+        OSError,
+        subprocess.TimeoutExpired,
+    ) as exc:
+        print(f"Blocked-By sync failed: {exc}", file=sys.stderr)
+        return 1
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/tools/board_sync/tests/test_details.py b/tools/board_sync/tests/test_details.py
new file mode 100644
index 0000000000000000000000000000000000000000..15be95dbc100441f8929227b6b8b306717b39a8b
--- /dev/null
+++ b/tools/board_sync/tests/test_details.py
@@ -0,0 +1,119 @@
+"""Isolated command checks for one issue, including its dependent issues."""
+
+import contextlib
+import io
+import json
+import os
+import sys
+import unittest
+from unittest.mock import Mock, patch
+
+from tools.board_sync import local_sync as sync
+
+
+class Preview(unittest.TestCase):
+    def invoke(self, args, before=(), after=(), *, invalid=False, write=False):
+        numbers = (2, 3, 7, 10, 11, 12, 20)
+        files = {
+            f".aitm/stories/000/{n}/story.md": (
+                f"---\nid: {n}\nstate: backlog\nblocked-by: "
+                f"{[b for d, b in after if d == n]}\n---\n"
+            )
+            for n in numbers
+        }
+        files[sync.BASELINE] = json.dumps({"schema": sync.SCHEMA, "edges": before})
+        gh = Mock(ref="refs/heads/planning")
+        gh.issues.return_value = {
+            n: sync.board.Issue(str(n), True, None) for n in numbers
+        }
+        gh.relationships.side_effect = [set(before), set(after)]
+        gh.branch_head.side_effect = ["base", "new", "new"]
+        gh.commit_files.return_value = "new"
+        stdout, stderr = io.StringIO(), io.StringIO()
+        with (
+            patch.dict(os.environ),
+            patch.object(sys, "argv", ["sync", *args]),
+            patch.object(sync, "GitHub", return_value=gh) as provider,
+            patch.object(
+                sync.board, "read_planning_files", return_value=("base", files)
+            ) as read,
+            contextlib.redirect_stdout(stdout),
+            contextlib.redirect_stderr(stderr),
+        ):
+            if invalid:
+                with self.assertRaises(SystemExit) as raised:
+                    sync.main()
+                self.assertNotEqual(raised.exception.code, 0)
+                provider.assert_not_called()
+                read.assert_not_called()
+                self.assertNotIn("Blocked-By single:", stderr.getvalue())
+                self.assertEqual(stdout.getvalue(), "")
+            else:
+                self.assertEqual(sync.main(), 0)
+                read.assert_called_once()
+        if not write:
+            gh.change_relationship.assert_not_called()
+            gh.commit_files.assert_not_called()
+            gh.write_blockers.assert_not_called()
+        return stdout.getvalue(), stderr.getvalue(), gh
+
+    def test_normal_output(self):
+        out, err, _ = self.invoke(["--check", "single", "7"], after=[(7, 2)])
+        self.assertEqual(out, "")
+        self.assertEqual(
+            err,
+            "Blocked-By single: 0 relationship removals, 1 additions, 3 planning files, 1 board fields.\n",
+        )
+        out, err, _ = self.invoke(["--check", "single", "7"])
+        self.assertEqual(out, "")
+        self.assertEqual(
+            err,
+            "Blocked-By single: 0 relationship removals, 0 additions, 2 planning files, 0 board fields.\n",
+        )
+
+    def test_normal_sync(self):
+        out, err, gh = self.invoke(["single", "7"], after=[(7, 2)], write=True)
+        self.assertEqual(out, "")
+        self.assertEqual(
+            err,
+            "Blocked-By single: 0 relationship removals, 1 additions, 3 planning files, 1 board fields.\n",
+        )
+        gh.change_relationship.assert_called_once_with("7", "2", add=True)
+        gh.commit_files.assert_called_once()
+        gh.write_blockers.assert_called_once_with("7", "#2")
+
+    def test_details(self):
+        cases = [
+            ([], [], "(none)", "(none)"),
+            ([], [(7, 2)], "#2 blocks #7", "(none)"),
+            ([(7, 3)], [], "(none)", "#3 blocks #7"),
+            (
+                [(7, 11), (7, 3)],
+                [(7, 10), (7, 2), (20, 7), (12, 7)],
+                "#2 blocks #7, #7 blocks #12, #7 blocks #20, #10 blocks #7",
+                "#3 blocks #7, #11 blocks #7",
+            ),
+        ]
+        for before, after, adds, removes in cases:
+            with self.subTest(before=before, after=after):
+                _, summary, _ = self.invoke(["--check", "single", "7"], before, after)
+                out, err, _ = self.invoke(
+                    ["--check", "--details", "single", "#7"], before, after
+                )
+                self.assertEqual(err, summary)
+                self.assertEqual(out, f"Add: {adds}\nRemove: {removes}\n")
+
+    def test_invalid(self):
+        for args in (
+            ["single", "7"],
+            ["--check", "single"],
+            ["--check", "single", "7", "3"],
+            ["--check", "single", "0"],
+            ["--check", "closed"],
+            ["--check", "open"],
+            ["--check", "backlog"],
+            ["--check", "add", "7", "3"],
+            ["--check", "remove", "7", "3"],
+        ):
+            with self.subTest(args=args):
+                self.invoke(["--details", *args], invalid=True)
diff --git a/tools/board_sync/tests/test_local_sync.py b/tools/board_sync/tests/test_local_sync.py
new file mode 100644
index 0000000000000000000000000000000000000000..2c528096e4e521df317d72d50324ad819f2ea942
--- /dev/null
+++ b/tools/board_sync/tests/test_local_sync.py
@@ -0,0 +1,285 @@
+import unittest
+from unittest.mock import Mock, call, patch
+
+from tools.board_sync import local_sync as sync
+from tools.board_sync.blocked_by import Issue
+from tools.board_sync.graphql_writes import MutationMismatch
+
+
+class ScopeTests(unittest.TestCase):
+    def test_single_includes_both_directions_while_batches_use_dependent_state(self):
+        issues = {1: Issue("a", True, None), 2: Issue("b", False, None)}
+        self.assertTrue(sync.in_scope("single", 2, (1, 2), issues))
+        self.assertTrue(sync.in_scope("single", 2, (2, 1), issues))
+        self.assertTrue(sync.in_scope("open", None, (1, 2), issues))
+        self.assertFalse(sync.in_scope("open", None, (2, 1), issues))
+        self.assertTrue(sync.in_scope("closed", None, (2, 1), issues))
+
+    def test_replays_and_disjoint_changes_preserve_prior_result(self):
+        edges = {(3, 1), (3, 2), (4, 1)}
+        planning = {(3, 2), (4, 1), (4, 2)}
+        github = {(3, 1), (4, 1)}
+        issues = {n: Issue(str(n), True, None) for n in range(1, 5)}
+        desired = sync.reconcile(edges, planning, github, "open", None, issues)
+        self.assertEqual(desired, {(4, 1), (4, 2)})
+        self.assertEqual(
+            sync.reconcile(desired, desired, desired, "open", None, issues), desired
+        )
+
+    def test_unselected_drift_is_not_propagated(self):
+        issues = {
+            1: Issue("a", True, None),
+            2: Issue("b", False, None),
+            3: Issue("c", True, None),
+        }
+        self.assertEqual(
+            sync.reconcile(set(), {(2, 1)}, {(3, 1)}, "open", None, issues),
+            {(3, 1)},
+        )
+
+
+class FileTests(unittest.TestCase):
+    def test_updates_only_frontmatter_and_preserves_body_bytes(self):
+        original = "---\r\nid: 4\r\nblocked-by: [7, 8]\r\nblocking: []\r\n---\r\nScope references #8.\r\n"
+        self.assertEqual(
+            sync.update_index(original, "blocked-by", {7}, {8}, {9}),
+            original.replace("blocked-by: [7, 8]", "blocked-by: [7, 9]"),
+        )
+
+    def test_planning_first_edit_repairs_reverse_index(self):
+        paths = {1: "first", 2: "second"}
+        files = {
+            "first": "---\nid: 1\nblocked-by: []\nblocking: []\n---\n",
+            "second": "---\nid: 2\nblocked-by: [1]\nblocking: []\n---\n",
+        }
+        edges = {(2, 1)}
+        changes = sync.story_changes(paths, files, edges, edges, set(), edges)
+        self.assertEqual(
+            changes, {"first": files["first"].replace("blocking: []", "blocking: [2]")}
+        )
+
+    def test_baseline_requires_agreement_to_bootstrap(self):
+        self.assertEqual(sync.read_baseline(None, {(2, 1)}, {(2, 1)}), {(2, 1)})
+        with self.assertRaisesRegex(ValueError, "baseline"):
+            sync.read_baseline(None, {(2, 1)}, set())
+
+
+class PublicationTests(unittest.TestCase):
+    def test_reconciles_again_after_a_concurrent_close_overlaps_board_write(self):
+        baseline = '{"schema":"aitm.dependency-baseline/v1","edges":[[1,2]]}\n'
+        stories = {
+            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
+            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
+            sync.BASELINE: baseline,
+        }
+        hosted = {
+            **stories,
+            sync.board.PROJECTION: sync.board.projection_text({1: (), 2: ()}),
+        }
+        github = Mock(ref="refs/heads/planning")
+        github.branch_head.side_effect = [
+            "base",
+            "local",
+            "hosted",
+            "hosted",
+            "hosted",
+            "hosted",
+        ]
+        github.issues.side_effect = [
+            {1: Issue("a", True, None), 2: Issue("b", True, None)},
+            {1: Issue("a", True, "#2"), 2: Issue("b", False, None)},
+        ]
+        github.relationships.return_value = {(1, 2)}
+        github.commit_files.return_value = "local"
+        with patch.object(
+            sync.board,
+            "read_planning_files",
+            side_effect=[("base", stories), ("hosted", hosted)],
+        ):
+            self.assertEqual(sync.run(github, "origin", "open", None), {1: (), 2: ()})
+
+        self.assertEqual(
+            github.write_blockers.call_args_list, [call("a", "#2"), call("a", None)]
+        )
+        github.commit_files.assert_called_once()
+
+    def test_existing_readback_reconciles_only_a_matching_field_after_refusal(self):
+        files = {
+            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
+            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
+            sync.BASELINE: '{"schema":"aitm.dependency-baseline/v1","edges":[[1,2]]}\n',
+        }
+        for value in ("#2", "#3"):
+            with self.subTest(value=value):
+                github = Mock(ref="refs/heads/planning")
+                github.branch_head.side_effect = ["base", "published", "published"]
+                github.issues.side_effect = [
+                    {1: Issue("a", True, None), 2: Issue("b", True, None)},
+                    {1: Issue("a", True, value)},
+                ]
+                github.relationships.return_value = {(1, 2)}
+                github.commit_files.return_value = "published"
+                failure = MutationMismatch("Unconfirmed field response")
+                github.write_blockers.side_effect = failure
+                with patch.object(
+                    sync.board, "read_planning_files", return_value=("base", files)
+                ):
+                    if value == "#2":
+                        self.assertEqual(
+                            sync.run(github, "origin", "open", None), {1: (2,), 2: ()}
+                        )
+                    else:
+                        with self.assertRaises(MutationMismatch) as raised:
+                            sync.run(github, "origin", "open", None)
+                        self.assertIs(raised.exception, failure)
+                github.write_blockers.assert_called_once_with("a", "#2")
+                self.assertEqual(
+                    github.issues.call_args_list, [call({1, 2}), call({1})]
+                )
+
+    def test_dependency_readback_mismatch_stops_planning_publication(self):
+        files = {
+            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: [2]\n---\n",
+            ".aitm/stories/000/2/story.md": "---\nid: 2\nstate: backlog\nblocked-by: []\n---\n",
+            sync.BASELINE: '{"schema":"aitm.dependency-baseline/v1","edges":[]}\n',
+        }
+        github = Mock(ref="refs/heads/planning")
+        github.branch_head.return_value = "base"
+        github.issues.return_value = {
+            1: Issue("a", True, None),
+            2: Issue("b", True, None),
+        }
+        github.relationships.side_effect = [set(), set()]
+        with patch.object(
+            sync.board, "read_planning_files", return_value=("base", files)
+        ):
+            with self.assertRaisesRegex(RuntimeError, "relationships changed"):
+                sync.run(github, "origin", "open", None)
+        github.change_relationship.assert_called_once_with("a", "b", add=True)
+        github.commit_files.assert_not_called()
+        github.write_blockers.assert_not_called()
+
+
+class LocalRefusalTests(unittest.TestCase):
+    def test_baseline_rejects_invalid_schema_edges_and_duplicates(self):
+        import json
+
+        for schema, edges, reason in (
+            ("old", [], "Invalid dependency baseline"),
+            (sync.SCHEMA, [[1, True]], "Invalid edge"),
+            (sync.SCHEMA, [[1, 2], [1, 2]], "Duplicate edge"),
+        ):
+            with (
+                self.subTest(schema=schema, edges=edges),
+                self.assertRaisesRegex(ValueError, reason),
+            ):
+                sync.read_baseline(
+                    json.dumps({"schema": schema, "edges": edges}), set(), set()
+                )
+
+    def test_existing_declarations_reject_duplicate_keys_and_invalid_indexes(self):
+        for content, reason in (
+            ("blocked-by: []\nblocked-by: [1]", "Duplicate"),
+            ("blocked-by: [true]", "Invalid"),
+            ("blocked-by: [1, 1]", "Invalid"),
+        ):
+            with (
+                self.subTest(content=content),
+                self.assertRaisesRegex(ValueError, reason),
+            ):
+                sync.update_index(
+                    f"---\n{content}\n---\n", "blocked-by", set(), set(), {1}
+                )
+        original = "---\nblocked-by: [1]\n---\n"
+        self.assertEqual(
+            sync.update_index(original, "blocked-by", {1}, set(), {1}), original
+        )
+
+    def test_single_scope_and_unknown_blockers_fail_before_writes(self):
+        files = {
+            ".aitm/stories/000/1/story.md": "---\nid: 1\nstate: backlog\nblocked-by: []\n---\n"
+        }
+        github = Mock(ref="refs/heads/planning")
+        github.issues.return_value = {1: Issue("one", True, None)}
+        github.relationships.return_value = set()
+        with patch.object(
+            sync.board, "read_planning_files", return_value=("base", files)
+        ):
+            with self.assertRaisesRegex(ValueError, "outside the planning backlog"):
+                sync.run_once(github, "origin", "single", 2)
+            with self.assertRaisesRegex(ValueError, "missing planning story"):
+                sync.run_once(github, "origin", "single", 1, edit=(1, 2), add=True)
+        github.change_relationship.assert_not_called()
+        github.commit_files.assert_not_called()
+
+    def test_check_projects_added_and_removed_relationships_without_mutation(self):
+        files = {
+            f".aitm/stories/000/{number}/story.md": f"---\nid: {number}\nstate: backlog\nblocked-by: {links}\n---\n"
+            for number, links in [(1, [2]), (2, []), (3, [])]
+        }
+        github = Mock(ref="refs/heads/planning")
+        github.issues.return_value = {
+            number: Issue(str(number), True, None) for number in range(1, 4)
+        }
+        github.relationships.return_value = {(1, 2)}
+        with patch.object(
+            sync.board, "read_planning_files", return_value=("base", files)
+        ):
+            self.assertEqual(
+                sync.run_once(
+                    github, "origin", "single", 1, edit=(1, 3), add=True, check=True
+                )[1],
+                (2, 3),
+            )
+            self.assertEqual(
+                sync.run_once(github, "origin", "single", 1, edit=(1, 2), check=True)[
+                    1
+                ],
+                (),
+            )
+        github.branch_head.assert_not_called()
+        github.change_relationship.assert_not_called()
+        github.commit_files.assert_not_called()
+
+    def test_cli_parses_edit_and_prints_read_only_backlog(self):
+        import io
+        from contextlib import redirect_stdout
+
+        for arguments, expected in (
+            (
+                ["--check", "add", "#1", "2"],
+                ("single", 1, {"edit": (1, 2), "add": True, "check": True}),
+            ),
+            (["backlog"], ("open", None, {"check": False})),
+        ):
+            output = io.StringIO()
+            with (
+                self.subTest(arguments=arguments),
+                patch.object(sync.sys, "argv", ["local_sync", *arguments]),
+                patch.dict(sync.os.environ, {}, clear=True),
+                patch.object(sync, "GitHub") as transport,
+                patch.object(sync, "run", return_value={1: (2,)}) as run,
+                redirect_stdout(output),
+            ):
+                self.assertEqual(sync.main(), 0)
+                mode, issue, options = expected
+                run.assert_called_once_with(
+                    transport.return_value, "origin", mode, issue, **options
+                )
+            if arguments == ["backlog"]:
+                self.assertIn('"blocked_by"', output.getvalue())
+
+    def test_cli_returns_failure_when_sync_is_refused(self):
+        import io
+        from contextlib import redirect_stderr
+
+        error = io.StringIO()
+        with (
+            patch.object(sync.sys, "argv", ["local_sync", "closed"]),
+            patch.dict(sync.os.environ, {}, clear=True),
+            patch.object(sync, "GitHub"),
+            patch.object(sync, "run", side_effect=RuntimeError("planning drift")),
+            redirect_stderr(error),
+        ):
+            self.assertEqual(sync.main(), 1)
+        self.assertIn("Blocked-By sync failed: planning drift", error.getvalue())
diff --git a/tools/ci/github_transport.py b/tools/ci/github_transport.py
new file mode 100644
index 0000000000000000000000000000000000000000..672dc859e2ceef7f29a22ff10f66d8d21d8c568a
--- /dev/null
+++ b/tools/ci/github_transport.py
@@ -0,0 +1,610 @@
+"""Bounded GitHub transport with explicit repository operations."""
+
+import json
+import math
+import os
+import re
+import select
+import shutil
+import subprocess
+import time
+from collections.abc import Mapping
+from contextlib import ExitStack
+from pathlib import Path
+from tempfile import TemporaryFile
+from typing import NamedTuple, Protocol
+from urllib.parse import parse_qsl, unquote, urlsplit
+
+HOST = "github.com"
+API_HOST = f"api.{HOST}"
+_MAX_GITHUB_DATABASE_ID = (1 << 63) - 1
+PLANNING_RELAY_REPOSITORY = "kburson/aitm"
+PLANNING_RELAY_REPOSITORY_ID = 1450406435
+PLANNING_RELAY_REF = "refs/heads/planning"
+_PLANNING_RELAY_EVENT = b'{"event_type":"aitm-planning-dependencies-changed"}'
+REPOSITORY = re.compile(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+")
+QUERY = re.compile(r"(?:\s|#[^\n]*(?:\n|$))*(?:query\b|\{)")
+LINK_PARAMETER = re.compile(r'\s*;\s*([\w-]+)\s*=\s*(?:"([^"]*)"|([^;\s,]+))')
+
+
+class GitHubTransportError(RuntimeError):
+    def __init__(
+        self,
+        kind: str,
+        message: str,
+        status: int | None = None,
+        *,
+        returncode: int | None = None,
+    ):
+        super().__init__(message)
+        self.kind = kind
+        self.status = status
+        self.returncode = returncode
+
+
+class ProcessOutput(NamedTuple):
+    returncode: int
+    stdout: bytes
+
+
+class Runner(Protocol):
+    def __call__(
+        self,
+        argv: tuple[str, ...],
+        *,
+        body: bytes | None,
+        credentials: Mapping[str, str],
+        timeout: float,
+        limit: int,
+    ) -> ProcessOutput: ...
+
+
+def run_bounded(
+    argv: tuple[str, ...],
+    *,
+    body: bytes | None,
+    credentials: Mapping[str, str],
+    timeout: float,
+    limit: int,
+) -> ProcessOutput:
+    if os.name != "posix":
+        raise GitHubTransportError("unsupported", "GitHub runner requires POSIX pipes")
+    deadline = time.monotonic() + timeout
+    data = bytearray()
+    try:
+        with ExitStack() as stack:
+            stdin = subprocess.DEVNULL
+            if body is not None:
+                # A file avoids a deadlock between stdin and bounded stdout.
+                stdin = stack.enter_context(TemporaryFile())
+                stdin.write(body)
+                stdin.seek(0)
+            process = stack.enter_context(
+                subprocess.Popen(
+                    argv,
+                    stdin=stdin,
+                    stdout=subprocess.PIPE,
+                    stderr=subprocess.DEVNULL,
+                    env=credentials,
+                )
+            )
+            try:
+                while True:
+                    remaining = deadline - time.monotonic()
+                    if (
+                        remaining <= 0
+                        or not select.select([process.stdout], [], [], remaining)[0]
+                    ):
+                        raise GitHubTransportError(
+                            "timeout", "GitHub command timed out"
+                        )
+                    chunk = os.read(
+                        process.stdout.fileno(), min(65536, limit + 1 - len(data))
+                    )
+                    if not chunk:
+                        break
+                    data.extend(chunk)
+                    if len(data) > limit:
+                        raise GitHubTransportError(
+                            "byte-limit", "GitHub byte limit exceeded"
+                        )
+                code = process.wait(timeout=max(0, deadline - time.monotonic()))
+            finally:
+                if process.poll() is None:
+                    process.kill()
+    except subprocess.TimeoutExpired:
+        raise GitHubTransportError("timeout", "GitHub command timed out") from None
+    except OSError:
+        raise GitHubTransportError(
+            "command", "GitHub command could not start or read"
+        ) from None
+    return ProcessOutput(code, bytes(data))
+
+
+class Response(NamedTuple):
+    headers: dict[str, str]
+    body: bytes
+    status: int
+    returncode: int
+
+
+def _response(output: ProcessOutput, *, parse_graphql_errors: bool = False) -> Response:
+    boundary = re.search(rb"\r?\n\r?\n", output.stdout)
+    lines = (
+        output.stdout[: boundary.start()].decode("latin-1").splitlines()
+        if boundary
+        else []
+    )
+    status_line = (
+        re.fullmatch(r"HTTP/\d+(?:\.\d+)? (\d{3})(?: .*)?", lines[0]) if lines else None
+    )
+    if status_line is None:
+        if output.returncode:
+            raise GitHubTransportError("command", "GitHub command failed")
+        raise GitHubTransportError("invalid-response", "invalid HTTP response")
+    status = int(status_line[1])
+    headers = {}
+    for line in lines[1:]:
+        key, separator, value = line.partition(":")
+        if not separator or not key:
+            raise GitHubTransportError(
+                "invalid-response", "invalid HTTP response header"
+            )
+        key = key.lower()
+        value = value.strip()
+        headers[key] = f"{headers[key]}, {value}" if key in headers else value
+
+    if (
+        status == 429
+        or status == 403
+        and ("retry-after" in headers or headers.get("x-ratelimit-remaining") == "0")
+    ):
+        kind = "rate-limit"
+    elif status in {401, 403, 404}:
+        kind = {401: "authentication", 403: "authorization", 404: "not-found"}[status]
+    elif not 200 <= status < 300:
+        kind = "provider"
+    elif output.returncode and not (
+        parse_graphql_errors and status == 200 and output.returncode == 1
+    ):
+        kind = "command"
+    else:
+        return Response(
+            headers, output.stdout[boundary.end() :], status, output.returncode
+        )
+    raise GitHubTransportError(
+        kind,
+        f"GitHub {kind} failure (HTTP {status})",
+        status,
+        returncode=output.returncode,
+    )
+
+
+def _json(body: bytes) -> object:
+    def unique(pairs):
+        result = dict(pairs)
+        if len(result) != len(pairs):
+            raise ValueError("duplicate key")
+        return result
+
+    def reject(_constant):
+        raise ValueError("nonfinite number")
+
+    try:
+        return json.loads(body, object_pairs_hook=unique, parse_constant=reject)
+    except (UnicodeError, ValueError, RecursionError):
+        raise GitHubTransportError("invalid-response", "invalid GitHub JSON") from None
+
+
+def _unsafe_reference(value: str) -> bool:
+    return any(char in "\\# {}" or ord(char) < 32 or ord(char) == 127 for char in value)
+
+
+class GhTransport:
+    """A GitHub.com client bound to a selected binary, repository and token."""
+
+    def __init__(
+        self,
+        executable: str | Path,
+        repository: str,
+        token: str,
+        *,
+        repository_id: int | None = None,
+        runner: Runner = run_bounded,
+        timeout: float = 90,
+        max_bytes: int = 16 * 1024 * 1024,
+        max_pages: int = 20,
+    ):
+        if not Path(executable).is_absolute():
+            raise ValueError("GitHub CLI executable must have an absolute path")
+        if not REPOSITORY.fullmatch(repository) or repository.split("/")[1] in {
+            ".",
+            "..",
+        }:
+            raise ValueError("invalid GitHub repository")
+        if repository_id is not None and (
+            type(repository_id) is not int or repository_id <= 0
+        ):
+            raise ValueError("invalid GitHub repository ID")
+        if (
+            not token
+            or _unsafe_reference(token)
+            or any(char.isspace() for char in token)
+        ):
+            raise ValueError("GitHub credential must be explicitly supplied")
+        if (
+            not math.isfinite(timeout)
+            or timeout <= 0
+            or max_bytes <= 0
+            or max_pages <= 0
+        ):
+            raise ValueError("invalid GitHub transport limits")
+        self._executable = os.fspath(executable)
+        self._repository = repository
+        self._repository_id = repository_id
+        self._credentials = {
+            "GH_HOST": HOST,
+            "GH_PROMPT_DISABLED": "1",
+            "GH_TOKEN": token,
+        }
+        self._runner = runner
+        self._timeout = timeout
+        self._max_bytes = max_bytes
+        self._max_pages = max_pages
+
+    @classmethod
+    def from_cli(
+        cls,
+        repository: str,
+        *,
+        runner: Runner = run_bounded,
+        max_bytes: int = 16 * 1024 * 1024,
+    ) -> "GhTransport":
+        """Carry the current GitHub.com CLI authentication into bounded reads."""
+        command = shutil.which("gh")
+        if command is None:
+            raise GitHubTransportError("command", "GitHub CLI is unavailable")
+        executable = Path(command).absolute()
+        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
+        if not token:
+            output = run_bounded(
+                (str(executable), "auth", "token", "--hostname", HOST),
+                body=None,
+                credentials={**os.environ, "GH_HOST": HOST, "GH_PROMPT_DISABLED": "1"},
+                timeout=90,
+                limit=4096,
+            )
+            if output.returncode != 0:
+                raise GitHubTransportError(
+                    "authentication", "GitHub.com CLI credential is unavailable"
+                )
+            try:
+                token = output.stdout.decode("ascii").strip()
+            except UnicodeError:
+                raise GitHubTransportError(
+                    "authentication", "GitHub.com CLI credential is invalid"
+                ) from None
+        try:
+            return cls(
+                executable, repository, token, runner=runner, max_bytes=max_bytes
+            )
+        except ValueError:
+            raise GitHubTransportError(
+                "configuration", "invalid GitHub CLI configuration"
+            ) from None
+
+    def _endpoint(self, endpoint: str) -> str:
+        if endpoint:
+            try:
+                parsed = urlsplit(endpoint)
+            except ValueError:
+                raise GitHubTransportError(
+                    "invalid-endpoint", "invalid endpoint"
+                ) from None
+            decoded = unquote(parsed.path)
+            if (
+                _unsafe_reference(endpoint)
+                or parsed.scheme
+                or parsed.netloc
+                or decoded.startswith("/")
+                or "\\" in decoded
+                or set(decoded.split("/")) & {".", ".."}
+            ):
+                raise GitHubTransportError("invalid-endpoint", "invalid endpoint")
+        return f"repos/{self._repository}" + (f"/{endpoint}" if endpoint else "")
+
+    def _request(
+        self,
+        method: str,
+        endpoint: str,
+        deadline: float,
+        limit: int,
+        body: bytes | None = None,
+        *,
+        parse_graphql_errors: bool = False,
+    ) -> tuple[Response, int]:
+        if parse_graphql_errors and (method != "POST" or endpoint != "graphql"):
+            raise ValueError("Only GraphQL can return a structured command error")
+        timeout = deadline - time.monotonic()
+        if timeout <= 0:
+            raise GitHubTransportError("timeout", "GitHub command timed out")
+        if limit <= 0 or (body is not None and len(body) > limit):
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        options = ("--input", "-") if body is not None else ()
+        output = self._runner(
+            (
+                self._executable,
+                "api",
+                "--hostname",
+                HOST,
+                "--include",
+                "--method",
+                method,
+                *options,
+                "--",
+                endpoint,
+            ),
+            body=body,
+            credentials=self._credentials.copy(),
+            timeout=timeout,
+            limit=limit,
+        )
+        if len(output.stdout) > limit:
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        return (
+            _response(output, parse_graphql_errors=parse_graphql_errors),
+            len(output.stdout),
+        )
+
+    def rest(self, endpoint: str = "", *, max_body: int | None = None) -> bytes:
+        limit = self._max_bytes
+        if max_body is not None:
+            if max_body <= 0:
+                raise ValueError("invalid GitHub body limit")
+            # Bound the included HTTP headers as well as the binary body.
+            limit = min(limit, max_body + 65536)
+        response, _ = self._request(
+            "GET", self._endpoint(endpoint), time.monotonic() + self._timeout, limit
+        )
+        if max_body is not None and len(response.body) > max_body:
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        return response.body
+
+    def rest_pages(
+        self, endpoint: str = "", *, repository_id: int | None = None
+    ) -> tuple[object, ...]:
+        path = self._endpoint(endpoint)
+        initial = urlsplit(path)
+        page_path = initial.path
+        allowed_paths = {f"/{page_path}"}
+        if repository_id is None:
+            repository_id = self._repository_id
+        elif (
+            type(repository_id) is not int
+            or repository_id <= 0
+            or self._repository_id not in (None, repository_id)
+        ):
+            raise GitHubTransportError(
+                "pagination", "invalid GitHub pagination repository ID"
+            )
+        if repository_id is not None:
+            suffix = page_path.removeprefix(self._endpoint(""))
+            allowed_paths.add(f"/repositories/{repository_id}{suffix}")
+        filters, pages_requested = _pagination_query(initial.query)
+        if not pages_requested:
+            pages_requested = ["1"]
+        if len(pages_requested) != 1 or not re.fullmatch(
+            r"[1-9][0-9]{0,8}", pages_requested[0]
+        ):
+            raise GitHubTransportError("pagination", "invalid initial GitHub page")
+        page_number = int(pages_requested[0])
+        deadline = time.monotonic() + self._timeout
+        remaining = self._max_bytes
+        pages = []
+        for _ in range(self._max_pages):
+            response, size = self._request("GET", path, deadline, remaining)
+            remaining -= size
+            pages.append(_json(response.body))
+            links = _next_links(response.headers.get("link", ""))
+            if not links:
+                return tuple(pages)
+            page_number += 1
+            path = _next_page(links, page_path, allowed_paths, filters, page_number)
+        raise GitHubTransportError(
+            "pagination", "GitHub pagination page limit exceeded"
+        )
+
+    def dispatch_delivery_workflow(
+        self,
+        workflow_id: int,
+        ref: str,
+        nonce: str,
+        *,
+        candidate_commit: str,
+        candidate_tree: str,
+    ) -> int:
+        """Submit one delivery dispatch and require its repository-bound run details."""
+        if (
+            type(workflow_id) is not int
+            or not 0 < workflow_id <= _MAX_GITHUB_DATABASE_ID
+            or not isinstance(ref, str)
+            or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]{0,254}", ref)
+            or ".." in ref
+            or ref.endswith(".")
+            or any(
+                not part or part.startswith(".") or part.endswith(".lock")
+                for part in ref.split("/")
+            )
+            or not isinstance(nonce, str)
+            or not re.fullmatch(r"[0-9a-f]{64}", nonce)
+            or any(
+                not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value)
+                for value in (candidate_commit, candidate_tree)
+            )
+        ):
+            raise GitHubTransportError(
+                "configuration", "invalid delivery workflow dispatch"
+            )
+        payload = json.dumps(
+            {
+                "ref": ref,
+                "inputs": {
+                    "dispatch_value": nonce,
+                    "candidate_commit": candidate_commit,
+                    "candidate_tree": candidate_tree,
+                },
+                "return_run_details": True,
+            }
+        ).encode()
+        receipt, _ = self._request(
+            "POST",
+            self._endpoint(f"actions/workflows/{workflow_id}/dispatches"),
+            time.monotonic() + self._timeout,
+            self._max_bytes,
+            payload,
+        )
+        if receipt.status != 200:
+            raise GitHubTransportError(
+                "invalid-response",
+                "delivery workflow dispatch did not return HTTP 200",
+                receipt.status,
+            )
+        details = _json(receipt.body)
+        run_id = details.get("workflow_run_id") if isinstance(details, dict) else None
+        if (
+            type(run_id) is not int
+            or not 0 < run_id <= _MAX_GITHUB_DATABASE_ID
+            or details.get("run_url")
+            != f"https://{API_HOST}/repos/{self._repository}/actions/runs/{run_id}"
+            or details.get("html_url")
+            != f"https://{HOST}/{self._repository}/actions/runs/{run_id}"
+        ):
+            raise GitHubTransportError(
+                "invalid-response", "invalid delivery workflow dispatch run details"
+            )
+        return run_id
+
+    def dispatch_planning_relay(self, source_ref: str) -> None:
+        """Send only the planning push notification after checking the target ID."""
+        if (
+            self._repository != PLANNING_RELAY_REPOSITORY
+            or self._repository_id != PLANNING_RELAY_REPOSITORY_ID
+            or source_ref != PLANNING_RELAY_REF
+        ):
+            raise GitHubTransportError("configuration", "invalid planning relay target")
+        deadline = time.monotonic() + self._timeout
+        identity, used = self._request(
+            "GET", self._endpoint(""), deadline, self._max_bytes
+        )
+        target = _json(identity.body)
+        if (
+            identity.status != 200
+            or not isinstance(target, dict)
+            or type(target.get("id")) is not int
+            or target["id"] != self._repository_id
+            or target.get("full_name") != self._repository
+        ):
+            raise GitHubTransportError(
+                "invalid-response", "planning relay repository identity disagrees"
+            )
+        receipt, _ = self._request(
+            "POST",
+            self._endpoint("dispatches"),
+            deadline,
+            self._max_bytes - used,
+            _PLANNING_RELAY_EVENT,
+        )
+        if receipt.status != 204 or receipt.body:
+            raise GitHubTransportError(
+                "invalid-response",
+                "planning relay dispatch did not return an empty HTTP 204",
+            )
+
+    def graphql(
+        self,
+        query: str,
+        variables: Mapping[str, object] | None = None,
+        *,
+        limit: int | None = None,
+    ) -> dict[str, object]:
+        if not QUERY.match(query):
+            raise GitHubTransportError("graphql", "expected a read-only GraphQL query")
+        payload = json.dumps(
+            {"query": query, "variables": dict(variables or {})}, allow_nan=False
+        )
+        response, _ = self._request(
+            "POST",
+            "graphql",
+            time.monotonic() + self._timeout,
+            self._max_bytes if limit is None else min(limit, self._max_bytes),
+            payload.encode(),
+        )
+        document = _json(response.body)
+        if (
+            not isinstance(document, dict)
+            or document.get("errors", []) != []
+            or not isinstance(document.get("data"), dict)
+        ):
+            raise GitHubTransportError(
+                "graphql", "GitHub GraphQL returned incomplete data"
+            )
+        return document["data"]
+
+
+def _next_links(header: str) -> list[str]:
+    if not header:
+        return []
+    links = []
+    for entry in re.split(r",\s*(?=<)", header.strip()):
+        target, separator, params = entry.partition(">")
+        if not separator or not target.startswith("<"):
+            raise GitHubTransportError("pagination", "invalid GitHub pagination link")
+        while params.strip():
+            parameter = LINK_PARAMETER.match(params)
+            if parameter is None:
+                raise GitHubTransportError(
+                    "pagination", "invalid GitHub pagination relation"
+                )
+            name, quoted, unquoted = parameter.groups()
+            value = quoted if quoted is not None else unquoted
+            if name.lower() == "rel" and "next" in value.lower().split():
+                links.append(target[1:])
+            params = params[parameter.end() :]
+    return links
+
+
+def _pagination_query(query: str) -> tuple[list[tuple[str, str]], list[str]]:
+    pairs = parse_qsl(query, keep_blank_values=True)
+    return (
+        sorted((key, value) for key, value in pairs if key != "page"),
+        [value for key, value in pairs if key == "page"],
+    )
+
+
+def _next_page(
+    links: list[str],
+    path: str,
+    allowed_paths: set[str],
+    filters: list[tuple[str, str]],
+    page_number: int,
+) -> str:
+    if len(links) != 1 or _unsafe_reference(links[0]):
+        raise GitHubTransportError("pagination", "invalid GitHub pagination link")
+    try:
+        target = urlsplit(links[0])
+    except ValueError:
+        raise GitHubTransportError(
+            "pagination", "invalid GitHub pagination link"
+        ) from None
+    target_filters, target_pages = _pagination_query(target.query)
+    if (
+        target.scheme != "https"
+        or target.netloc != API_HOST
+        or target.path not in allowed_paths
+        or target_filters != filters
+        or target_pages != [str(page_number)]
+    ):
+        raise GitHubTransportError(
+            "pagination", "GitHub pagination link changed target"
+        )
+    return f"{path}?{target.query}"
diff --git a/tools/ci/path_map.py b/tools/ci/path_map.py
new file mode 100644
index 0000000000000000000000000000000000000000..5e5f27ab71413b168b58d9c747af13637db8bdc1
--- /dev/null
+++ b/tools/ci/path_map.py
@@ -0,0 +1,484 @@
+"""Select PR tests using a reviewed base map and the two exact Git trees."""
+
+import argparse
+import json
+import os
+import re
+import shutil
+import subprocess
+from dataclasses import dataclass
+from hashlib import sha256
+from pathlib import Path
+from select import select as read_ready
+from time import monotonic
+
+MAP_PATH = "tools/ci/path_map.json"
+SELECTOR_PATH = "tools/ci/path_map.py"
+MAP_SCHEMA = "aitm.path-map/v2"
+SELECTION_SCHEMA = "aitm.path-selection/v2"
+_PACKAGE = "packages/aitm-usage/"
+_EXTRA_CONSUMERS = {
+    ".github/workflows/ci.yml",
+    "tools/ci/pytest_evidence.py",
+    "tools/ci/tests/test_cli_evidence.py",
+}
+_COMPARE_FILE_LIMIT = 300
+
+
+def full_suite_needed(event, mode, cache_hit):
+    """Whether a narrowed PR needs its extra full suite."""
+    if event == "push" or mode == "full":
+        return False
+    if mode not in {"mapped", "checks"} or cache_hit not in {True, False}:
+        return True
+    return not cache_hit
+
+
+def _digest(value, size):
+    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{size}}}", value)
+
+
+def cache_key(pull_number, selection, *, base, policy):
+    """A successful full run applies only to this PR and selection context."""
+    key = selection.get("key") if isinstance(selection, dict) else None
+    if (
+        type(pull_number) is not int
+        or pull_number <= 0
+        or not _digest(base, 40)
+        or not _digest(policy, 64)
+        or not _digest(key, 64)
+    ):
+        raise ValueError("invalid full-suite cache key")
+    return f"pr-{pull_number}-full-v2-{base}-{policy}-{key}"
+
+
+def _json_digest(value):
+    return sha256(
+        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
+    ).hexdigest()
+
+
+def paths_from_compare(document):
+    """Retain both names of a move and reject incomplete compare responses."""
+    files = document.get("files") if isinstance(document, dict) else None
+    if not isinstance(files, list) or len(files) >= _COMPARE_FILE_LIMIT:
+        return None
+    paths = []
+    for item in files:
+        if not isinstance(item, dict):
+            return None
+        name = item.get("filename")
+        if not isinstance(name, str) or not name:
+            return None
+        paths.append(name)
+        if "previous_filename" in item or item.get("status") in {"renamed", "copied"}:
+            previous = item.get("previous_filename")
+            if not isinstance(previous, str) or not previous:
+                return None
+            paths.append(previous)
+    return paths
+
+
+def _unsafe(path):
+    return (
+        not isinstance(path, str)
+        or "\\" in path
+        or any(part in {"", ".", ".."} for part in path.split("/"))
+    )
+
+
+def _names(values):
+    return (
+        isinstance(values, list)
+        and all(isinstance(item, str) and item for item in values)
+        and len(set(values)) == len(values)
+    )
+
+
+def _validate_map(document):
+    if not isinstance(document, dict) or document.get("schema") != MAP_SCHEMA:
+        raise ValueError("invalid path map")
+    for key in ("full_prefixes", "full_names"):
+        if not _names(document.get(key)):
+            raise ValueError("invalid full-suite policy")
+    rules = document.get("rules")
+    children = document.get("children")
+    if (
+        not isinstance(rules, list)
+        or not isinstance(children, dict)
+        or not children
+        or any(not label or _unsafe(path) for label, path in children.items())
+    ):
+        raise ValueError("invalid path map")
+    declared = set()
+    for rule in rules:
+        path = rule.get("prefix") if isinstance(rule, dict) else None
+        if (
+            _unsafe(path)
+            or path in declared
+            or not isinstance(rule.get("reason"), str)
+            or not rule["reason"]
+            or "tests" in rule
+            and (
+                not _names(rule["tests"])
+                or any(_unsafe(test) for test in rule["tests"])
+            )
+            or rule.get("tests")
+            and not _digest(rule.get("consumer_digest"), 64)
+        ):
+            raise ValueError("invalid or duplicate path rule")
+        declared.add(path)
+
+
+class TrustedGitError(ValueError):
+    """The trusted Git executable or its bounded result was unavailable."""
+
+
+@dataclass(frozen=True, slots=True)
+class GitTreeEntry:
+    path: bytes
+    mode: str
+    kind: str
+    object_id: str
+
+
+class TrustedGit:
+    """Read exact Git objects from trusted system Git without ambient Git settings."""
+
+    def __init__(self, root: Path, *, executable: Path | None = None):
+        if executable is None:
+            selected = shutil.which("git", path=os.defpath)
+            executable = Path(selected) if selected else None
+        if executable is None or not executable.is_absolute():
+            raise TrustedGitError("an absolute trusted Git executable is required")
+        self.root = root
+        self.executable = executable
+        self.environment = {
+            "PATH": os.defpath,
+            "LC_ALL": "C",
+            "GIT_ALLOW_PROTOCOL": "",
+            "GIT_ATTR_NOSYSTEM": "1",
+            "GIT_CONFIG_GLOBAL": os.devnull,
+            "GIT_CONFIG_NOSYSTEM": "1",
+            "GIT_NO_LAZY_FETCH": "1",
+            "GIT_NO_REPLACE_OBJECTS": "1",
+            "GIT_TERMINAL_PROMPT": "0",
+        }
+
+    def _read(self, *args: str, maximum: int = 64 << 20) -> bytes:
+        deadline = monotonic() + 90
+        output = bytearray()
+        try:
+            with subprocess.Popen(
+                [
+                    self.executable,
+                    "--no-optional-locks",
+                    "--no-pager",
+                    "-c",
+                    "core.fsmonitor=false",
+                    *args,
+                ],
+                cwd=self.root,
+                env=self.environment,
+                stdin=subprocess.DEVNULL,
+                stdout=subprocess.PIPE,
+                stderr=subprocess.DEVNULL,
+            ) as process:
+                try:
+                    while True:
+                        remaining = deadline - monotonic()
+                        if (
+                            remaining <= 0
+                            or not read_ready([process.stdout], [], [], remaining)[0]
+                        ):
+                            raise TrustedGitError("trusted Git read timed out")
+                        data = os.read(
+                            process.stdout.fileno(),
+                            min(65536, maximum + 1 - len(output)),
+                        )
+                        if not data:
+                            break
+                        output.extend(data)
+                        if len(output) > maximum:
+                            raise TrustedGitError(
+                                "trusted Git output exceeded its limit"
+                            )
+                    if process.wait(timeout=max(0, deadline - monotonic())):
+                        raise TrustedGitError("trusted Git read failed")
+                finally:
+                    if process.poll() is None:
+                        process.kill()
+        except (OSError, subprocess.TimeoutExpired) as error:
+            raise TrustedGitError("trusted Git read could not complete") from error
+        return bytes(output)
+
+    @staticmethod
+    def _exact(revision: str) -> str:
+        if not _digest(revision, 40):
+            raise TrustedGitError("an exact Git revision is required")
+        return revision
+
+    def _oid(self, *args: str) -> str:
+        raw = self._read(*args, maximum=4096)
+        if not re.fullmatch(rb"[0-9a-f]{40}\n", raw):
+            raise TrustedGitError("trusted Git returned an invalid object ID")
+        return raw[:-1].decode("ascii")
+
+    def head(self) -> str:
+        return self._oid("rev-parse", "HEAD")
+
+    def fetched_commit(self) -> str:
+        return self._oid("rev-parse", "FETCH_HEAD")
+
+    def private_commit(self, ref: str) -> str:
+        if re.fullmatch(r"refs/aitm/board-fetch/[0-9a-f]{32}", ref) is None:
+            raise TrustedGitError("expected a private planning fetch ref")
+        return self._oid("rev-parse", "--verify", f"{ref}^{{commit}}")
+
+    def tree(self, revision: str) -> str:
+        return self._oid("rev-parse", f"{self._exact(revision)}^{{tree}}")
+
+    def parents(self, revision: str) -> tuple[str, ...]:
+        raw = self._read(
+            "show", "-s", "--format=%P", self._exact(revision), maximum=4096
+        )
+        parents = tuple(raw.decode("ascii").split())
+        return tuple(self._exact(parent) for parent in parents)
+
+    def raw_tree(self, revision: str, *paths: str, maximum: int = 64 << 20) -> bytes:
+        return self._read(
+            "--literal-pathspecs",
+            "ls-tree",
+            "--full-tree",
+            "-rz",
+            self._exact(revision),
+            "--",
+            *paths,
+            maximum=maximum,
+        )
+
+    def entries(
+        self, revision: str, *paths: str, maximum: int = 64 << 20
+    ) -> tuple[GitTreeEntry, ...]:
+        data = self.raw_tree(revision, *paths, maximum=maximum)
+        if data and not data.endswith(b"\0"):
+            raise TrustedGitError("trusted Git returned incomplete tree entries")
+        entries = []
+        for line in data.split(b"\0")[:-1]:
+            metadata, path = line.split(b"\t", 1)
+            mode, kind, blob = metadata.decode("ascii").split()
+            entries.append(GitTreeEntry(path, mode, kind, self._exact(blob)))
+        return tuple(entries)
+
+    def tracked_paths(self) -> tuple[bytes, ...]:
+        if (
+            self._read(
+                "rev-parse", "--is-inside-work-tree", "--show-prefix", maximum=4096
+            )
+            != b"true\n\n"
+        ):
+            raise TrustedGitError("--root must be the Git repository root")
+        return tuple(
+            name
+            for name in self._read("ls-files", "-z", "--cached").split(b"\0")
+            if name
+        )
+
+    def blob(self, object_id: str) -> bytes:
+        return self._read("cat-file", "blob", self._exact(object_id))
+
+    def hash_file(self, executable: Path) -> str:
+        return self._oid("hash-object", "--no-filters", "--", str(executable))
+
+    def status(self) -> bytes:
+        return self._read(
+            "status", "--porcelain", "--untracked-files=no", maximum=1 << 20
+        )
+
+    def archive(self, revision: str) -> bytes:
+        return self._read("archive", self._exact(revision), maximum=256 << 20)
+
+    def raw_diff(self, base: str, tested: str) -> bytes:
+        return self._read(
+            "diff",
+            "--raw",
+            "-z",
+            "--no-renames",
+            "--no-ext-diff",
+            self._exact(base),
+            self._exact(tested),
+        )
+
+
+def read_tree(revision):
+    return {
+        entry.path.decode("utf-8"): {
+            "mode": entry.mode,
+            "type": entry.kind,
+            "sha": entry.object_id,
+        }
+        for entry in TrustedGit(Path.cwd()).entries(revision)
+    }
+
+
+def consumer_digest(entries, input_path, full_names):
+    """Bind each declaration to the audited package and canonical CI consumers."""
+    inventory = [
+        [path, entry["mode"], entry["sha"]]
+        for path, entry in sorted(entries.items())
+        if path != input_path
+        and entry["type"] != "tree"
+        and (
+            path.startswith(_PACKAGE)
+            or path in _EXTRA_CONSUMERS
+            or path.rsplit("/", 1)[-1] in full_names
+        )
+    ]
+    return _json_digest(inventory)
+
+
+def _regular(entry):
+    return entry.get("type") == "blob" and entry.get("mode") in {"100644", "100755"}
+
+
+def _path_disposition(path, rule, base, candidate, document):
+    if path.rsplit("/", 1)[-1] in document["full_names"] or path.startswith(
+        tuple(document["full_prefixes"])
+    ):
+        return "full", "CI control or shared setup", []
+    if rule is None:
+        return "full", "unclassified input", []
+    if "tests" not in rule:
+        return "full", rule["reason"], []
+    if base is None or candidate is None:
+        return "full", "missing exact tree inputs", []
+    prior, current = base.get(path, {}), candidate.get(path, {})
+    if not (_regular(prior) and _regular(current) and prior["mode"] == current["mode"]):
+        return "full", "added, removed or changed file type or mode", []
+    tests = sorted(rule["tests"])
+    if not tests:
+        return "checks", rule["reason"], []
+    if any(not _regular(candidate.get(test, {})) for test in tests):
+        return "full", "selected test module is missing or non-regular", []
+    if consumer_digest(base, path, document["full_names"]) != rule["consumer_digest"]:
+        return "full", "audited consumer scope changed", []
+    return "mapped", rule["reason"], tests
+
+
+def select(paths, document, *, base=None, candidate=None):
+    """Explain each changed path and fall back if any input is uncertain."""
+    try:
+        _validate_map(document)
+    except ValueError:
+        return _selection("full", [], [], {}, "invalid trusted path map")
+    if not paths or any(_unsafe(path) for path in paths):
+        return _selection("full", [], [], document["children"], "incomplete path input")
+    rules = {rule["prefix"]: rule for rule in document["rules"]}
+    evidence = []
+    for path in sorted(set(paths)):
+        disposition, reason, tests = _path_disposition(
+            path, rules.get(path), base, candidate, document
+        )
+        evidence.append(
+            {"path": path, "disposition": disposition, "reason": reason, "tests": tests}
+        )
+    full = any(row["disposition"] == "full" for row in evidence)
+    tests = [] if full else sorted({test for row in evidence for test in row["tests"]})
+    mode = "full" if full else "mapped" if tests else "checks"
+    return _selection(mode, tests, evidence, document["children"])
+
+
+def _selection(mode, tests, paths, children, reason=None):
+    result = {
+        "schema": SELECTION_SCHEMA,
+        "mode": mode,
+        "tests": tests,
+        "key": "full"
+        if mode == "full"
+        else _json_digest({"mode": mode, "tests": tests}),
+        "source": "base",
+        "children": children,
+        "paths": paths,
+    }
+    if reason:
+        result["reason"] = reason
+    return result
+
+
+def _files(entries):
+    return {
+        path: {key: entry[key] for key in ("mode", "type", "sha")}
+        for path, entry in entries.items()
+        if entry["type"] != "tree"
+    }
+
+
+def select_trees(base, candidate, document):
+    base = _files(base)
+    candidate = _files(candidate)
+    paths = [
+        path
+        for path in base.keys() | candidate.keys()
+        if base.get(path) != candidate.get(path)
+    ]
+    return select(paths, document, base=base, candidate=candidate)
+
+
+def select_candidate(base_oid, pull_number, base, candidate, document):
+    selection = select_trees(base, candidate, document)
+    if selection["mode"] != "full":
+        policy = _json_digest([base[path]["sha"] for path in (SELECTOR_PATH, MAP_PATH)])
+        selection["cache_key"] = cache_key(
+            pull_number, selection, base=base_oid, policy=policy
+        )
+    return selection
+
+
+class _PathMapFilesystem:
+    """Read the specified CLI input as UTF-8 with normal newline handling."""
+
+    @staticmethod
+    def read_utf8(path: Path) -> str:
+        return path.read_text(encoding="utf-8")
+
+
+_filesystem = _PathMapFilesystem()
+
+
+def main(argv=None):
+    parser = argparse.ArgumentParser(description=__doc__)
+    parser.add_argument("--map", required=True, type=Path)
+    source = parser.add_mutually_exclusive_group(required=True)
+    source.add_argument("--changed-from", type=Path)
+    source.add_argument("--compare", type=Path)
+    source.add_argument("--base")
+    parser.add_argument("--candidate")
+    parser.add_argument("--pull-number", type=int)
+    args = parser.parse_args(argv)
+    try:
+        document = json.loads(_filesystem.read_utf8(args.map))
+    except (OSError, ValueError):
+        document = None
+    if args.base:
+        if args.candidate is None or args.pull_number is None:
+            parser.error("--base requires --candidate and --pull-number")
+        result = select_candidate(
+            args.base,
+            args.pull_number,
+            read_tree(args.base),
+            read_tree(args.candidate),
+            document,
+        )
+    else:
+        paths = (
+            paths_from_compare(json.loads(_filesystem.read_utf8(args.compare)))
+            if args.compare
+            else _filesystem.read_utf8(args.changed_from).splitlines()
+        )
+        result = select(paths, document)
+    print(json.dumps(result, sort_keys=True))
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/uv.lock b/uv.lock
new file mode 100644
index 0000000000000000000000000000000000000000..dcb1afe1066134d56c162fcb85752472aaeb054d
--- /dev/null
+++ b/uv.lock
@@ -0,0 +1,8 @@
+version = 1
+revision = 3
+requires-python = ">=3.13"
+
+[[package]]
+name = "fixture-board-preview"
+version = "0.1.0"
+source = { virtual = "." }
END-1457-cefec159c90944f6863cea0654e8423705509b17
