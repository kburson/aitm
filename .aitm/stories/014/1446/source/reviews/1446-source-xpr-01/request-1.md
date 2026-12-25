Formal independent direct Grok 4.7 High XPR of kburson/aitm PR #1451, story #1446. Round 1. Author and responder Codex. Exact head bafdbc6ba8ed47f92ef1a46f72b8104d84091716 tree 63ffc30ad6da7a2a755ce7c7ac3978b68683c93e base d948ddf54473c4339650adbe1e22c1791306191a. No tools, external access or delegation. Review full diff, implementation correctness, scope, regressions, tests and explicit CI control disposition (five narrowly fingerprinted sites, test file and catalog). Independent verdict under 450 words. State ACCEPT or REVISE naming exact head and tree. State if the CI control changes are acceptable and give open findings with IDs or explicitly none. Accept only if all material findings resolved. Trusted verifier requires the independently reviewed tree so runs after this verdict. No native approval claimed.
STORY
---
schema: "aitm.story/v0"
id: 1446
title: "[Defect] Detect a mismatched installed launcher before starting native work"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1446"
parent: null
rank: 110
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:49Z"
updated: "2026-12-25T05:11:54Z"
last-branch: "planning"
estimate: {"agent-hours": 2, "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/launcher.md"], "plan": ["plan/launcher.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Detect a mismatched installed launcher before starting native work

Blocks #1402 · P0 · Rank 110 · S · Estimate 2 agent-hours

## Failure

The PATH build `0edce47af26f` and reviewed Core report the same version. Only the reviewed entry point accepts the draft issuer, plan-entry issuer and projection reader. A version check alone can select an unusable runtime.

## Smallest deliverable

For this adoption run, resolve the explicitly pinned isolated installation and verify its interpreter, package bytes, imports and required interfaces before any command with effects. Report the selected build and any mismatch. Verify the draft issuer, plan-entry issuer and projection reader parameters explicitly.

## Independent acceptance

Exercise two same-version builds. The stale build stops before any write. The approved build runs one disconnected read through the selected entry point. A changed payload fails. Preserve the selection receipt across a second invocation. Assert zero external sends.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop before changing PATH or installing globally. Leave general release selection to #1260 and #1264. Selection alone grants no hosted authority. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1446 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
ACCEPTED DESIGN AND PLAN
# #1446 · Verify the isolated adoption launcher

At the same Core 0.1.0 label, the installed PATH command at 0edce47af26f lacks all three injection ports. A version check would pass. Qualify the explicit private macOS installation for this adoption rehearsal only. The check must run outside the possibly stale package, before using it. No PATH lookup for aitm, global installation, provider connection, authorization, general release selector or adapter decision.

## Reviewed inputs

Trusted tool from the reviewed checkout, absolute private venv root and wheel directory supplied by the operator. Bind these fixed SHA-256 pins independently of the installation. No reading expected hashes from the target's RECORD or generating them from the candidate on first use.

| Input | SHA-256 |
|---|---|
| CPython 3.13.9 macOS arm64 executable | b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a |
| uv console script after its exact absolute bin/python shebang and LF | f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4 |
| aitm_core-0.1.0-py3-none-any.whl | 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 |
| aitm_github-0.2.0-py3-none-any.whl | a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa |

Selected source d948ddf54473c4339650adbe1e22c1791306191a includes the landed #1445 mapper. The retained Core wheel matches that tree. GitHub payload is unchanged from 4637c7bc4. Prove both against source on replay. Treat the OS, trusted bootstrap, standard library, locked third-party dependencies and private, quiescent directories as trusted. No claim against hostile concurrent replacement. Never take a path or receipt as permission for later work.

## Selection boundary

A trusted standard-library qualification script verifies the explicit bin/python bytes before dispatch, and verifies bin/aitm is the expected regular launcher for this venv. Use an isolated interpreter with site startup and bytecode writes disabled. Recheck in the selected process and confirm its actual executable, version and flags. Avoid ambient imports, startup hooks and cached bytecode. Compare every installed file under aitm_core and aitm_github to the independently pinned wheel members before importing either. Reject unexpected payloads, symlinks, escapes, missing files, unreadable data and changed bytes. Exclude ordinary __pycache__ only when those caches cannot load. Validate import origins for both roots, the CLI module and loaded package modules against the exact site and verified files. Fail closed on shadowing. Require main to explicitly accept draft_issuer, plan_entry_issuer and projection_reader as keyword parameters with None defaults and allow no-argument binding. Variadic kwargs alone never suffice.

Invoke only that verified callable in that same process with fixed argv for one disconnected read, the JSON migrate v0 dry run on planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 with planning and trunk refs. No forwarded commands, injections or credentials. Confirm completion and pinned report identity. Run under external network denial in a clean environment. No writes by the selector or native changes. A mismatch exits nonzero with the failing boundary and expected build, without running the read or publishing success. Recheck each invocation.

## Receipt and independence

Return deterministic JSON on stdout after successful verification and read. Bind build, selected location by digest, actual interpreter and launcher digests, package pins, validated imports and interfaces, input and result digest. No secrets or absolute machine paths in public evidence. The caller saves the first receipt without overwrite and compares a fresh second invocation against it. Failure leaves the retained receipt intact. This proves repeatable selection and a disconnected read only. Any later effect needs a fresh check and separate authority.
# #1446 · Implementation plan

Design SHA-256 cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0. Base d948ddf54473c4339650adbe1e22c1791306191a. Standalone target trunk. Codex implements and owns closure. Four active agent-hours maximum including review. Record waits and actual effort separately.

1. Record separate direct Grok 4.7 High XPR acceptances on this plan and the exact design using the user-selected roles in direct-review.md. No old tool. Recheck owner, scope, dependencies, base, delivery admission and JIT. Stop on scope drift or missing required proof. Work in a dedicated branch and worktree only after gates pass.
2. Start isolated red tests in tools/ci/tests/test_adoption_launcher.py. Inject fake observers and read callables or temporary miniature wheels with independent test pins. Test refusal before dispatch on wrong interpreter and launcher, changed, missing, extra and linked payloads, wrong import origins and missing, variadic-only or incompatible ports. Cover a valid read, repeat, nonzero and invalid read results. Verify call counts, deterministic receipt and absence of success on failure. No new integration suite.
3. Add tools/qualification/adoption_launcher.py outside the installed package. Keep verification separate from the effect boundary. Use strict absolute canonical inputs, trusted launcher-body and interpreter pins, exact shebang, stable wheel names and full package comparison. Reject shadow candidates before import. Run the verified bin/python under -I -S -B -X pycache_prefix=/dev/null. The -X argument sets the prefix in-process before imports. Verify sys.pycache_prefix equals /dev/null and all isolation flags before inspecting or importing packages. No reliance on environment variables or -B alone. Reject if bypass is inactive. Only then ignore ordinary __pycache__ subdirectories. Reject linked payloads and unrelated files including adjacent sourceless .pyc files. Keep the explicit venv executable path even when its binary is a symlink. Reverify in the child. Use only standard library until both packages pass. Append just the selected site to isolated stdlib paths. Check import origins, the three explicit keyword ports and callable binding. The approved callable and read run in that process. Once only, call the verified main with no injections using argv "aitm --json migrate v0 --dry-run --tip 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 --planning-branch planning --default-branch trunk". No writes, credentials, external sends or forwarded arguments. Capture exact UTF-8 stdout including final LF and require exit zero and SHA-256 b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb. This is the [prior installed result](https://github.com/kburson/aitm/blob/f7258866d3c8f82da3ba2a9c56401936708d6859/.aitm/stories/014/1445/plan/evidence/replay.txt#L3-L6) for that input and Core wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 from #1445 head 17bd2d0e3dc841df8a728096de2474978027ab92, tree identical to d948ddf54. Report bounded failure reasons and deterministic receipts. No user command passthrough or mutable approval cache.
4. Document the trusted invocation, offline environment, immutable receipt capture and limits in docs/learn/private-build.md. Keep existing rehearsal and hosted checks unchanged. Follow existing test catalog and external-call checks for any required classifications of these specific additions. No gate relaxation. Run focused and adjacent tests, formatting and applicable CI.
5. Under macOS network denial use separate private installations and independently compare the retained wheels against source. First test the real stale same-version build with approved reference wheels. Confirm failure before any read or write. Then run the approved build twice from the pinned repo with a clean environment and compare separate stdout receipts. Preserve the first one. Change only a disposable copy's installed payload and require refusal before dispatch. Also prove an interpreter or launcher mismatch. Record exact build, input pins, outcome, digest, durations, no sends and no launcher switch. If proof fails preserve the boundary. Do not modify the user's installation, PATH, history, issue identities, migration or hosted state.
6. Open a dedicated PR referencing #1446. Record exact base, head and tree, authenticated CI, trusted verification, SAR and separate independent Grok 4.7 High PR XPR. Retain every request, response, disposition, pin and result under #1446 on planning. Revalidate changed heads. Each review has its own 20 rounds. Repeat admission, merge after clearance, verify the delivered tree, sign off with cost evidence, complete housekeeping and reconcile linked PR, issue and Project. Never infer #1402 acceptance.
FULL PR DIFF
diff --git a/docs/learn/private-build.md b/docs/learn/private-build.md
index ba12c501927d552c5d73a19fdaf9852b525c3ba2..95b5780ce4e52d0c2c748e82600e25ca7b1e25e3 100644
--- a/docs/learn/private-build.md
+++ b/docs/learn/private-build.md
@@ -85,3 +85,50 @@ The example uses an existing story number. It does not authorize its execution.
 Use a canonical UUID for the cycle. Use `core-unit` only with a separately qualified environment and reviewed specification. Each successful assessment obtains two matching fresh reads. A check, including replay, takes another pair after receiving the journal result. Verification never launches work. An unrelated planning descendant can qualify when the six records are unchanged and ancestry from both the approved base and execution revision is confirmed. Keep the original evidence if a later assessment holds. Older receipts without the execution revision cannot establish ancestry.
 
 Only current successful verification exits zero. Failed checks exit 1, stale inputs or missing discrepancy review exit 2, and unavailable authority or evidence exits 5. Inspect is read-only and reports no execution verdict. A change restored between reads or made after the final observation can escape detection. Repeat verification at use. No command awards credit or changes workflow state.
+
+## Check the #1446 adoption launcher offline
+
+This one-run macOS arm64 check targets Core and GitHub from source
+`d948ddf54473c4339650adbe1e22c1791306191a`. The reviewed wheel hashes,
+CPython 3.13.9 executable hash and uv script body hash are in
+[the qualification script](../../tools/qualification/adoption_launcher.py).
+Use the retained wheels with those exact hashes. A rebuild or a matching
+version label does not establish that identity.
+
+Use a trusted checkout of the tool with the pinned planning history available.
+Set `TRUSTED_PYTHON` to the absolute path of a trusted CPython 3.13.9,
+`VENV` to the physical root of the selected private uv environment,
+`WHEELS` to the physical directory containing the two reviewed wheels and
+`EVIDENCE` to a fresh private directory outside the checkout. Keep the
+installation and wheels quiescent. The OS, standard library and independently
+qualified third-party dependencies are trusted. The verifier checks the two
+application packages and their imports. It does not audit dependencies or
+protect against a concurrent replacement.
+
+Run from the repository root. The shell retains the first stdout receipt.
+The sandbox denies networking and ordinary file writes, allowing Git to open
+`/dev/null`. Use only a successful, nonempty receipt.
+
+```sh
+(
+  set -euC
+  umask 077
+  check_adoption_launcher() {
+    env -i HOME="$EVIDENCE" PATH=/usr/bin:/bin GIT_OPTIONAL_LOCKS=0 \
+      GIT_ALLOW_PROTOCOL="" GIT_NO_LAZY_FETCH=1 /usr/bin/sandbox-exec \
+      -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
+      "$TRUSTED_PYTHON" -I -S -B -X pycache_prefix=/dev/null \
+      tools/qualification/adoption_launcher.py "$VENV" "$WHEELS"
+  }
+  check_adoption_launcher > "$EVIDENCE/first.json"
+  test -s "$EVIDENCE/first.json"
+  check_adoption_launcher > "$EVIDENCE/repeat.json"
+  cmp "$EVIDENCE/first.json" "$EVIDENCE/repeat.json"
+)
+```
+
+The selected interpreter rechecks the installation before loading application
+code. It calls the verified console entry point with no injected services for
+one pinned migration dry run. On failure, retain stderr, inspect the reported
+boundary and stop. A match grants no hosted authority, changes no user launcher
+and cannot authorize a later invocation. Recheck before further work.
diff --git a/tools/ci/category_sweep_catalog.tsv b/tools/ci/category_sweep_catalog.tsv
index 76594c2ac57b0d46443520e1726317705f4230f1..7f33ef7c50a95737b72a30a8a36004f985e55ed3 100644
--- a/tools/ci/category_sweep_catalog.tsv
+++ b/tools/ci/category_sweep_catalog.tsv
@@ -2397,6 +2397,14 @@ tools/board_sync/tests/test_local_sync.py::LocalRefusalTests::test_existing_decl
 tools/board_sync/tests/test_local_sync.py::LocalRefusalTests::test_single_scope_and_unknown_blockers_fail_before_writes	fast-unit	yes	yes
 tools/board_sync/tests/test_planning_git.py::PlanningGitTests::test_reads_exact_fetched_planning_and_regular_blobs	fast-unit	yes	yes
 tools/board_sync/tests/test_planning_git.py::PlanningGitTests::test_selected_nonregular_mode_refuses_before_blob_read	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_import_origin	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_isolation_flags	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_keyword_contract	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_refuse_before_dispatch	local-integration	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_selected_process_is_explicit	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_shadow_refused_before_import	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_single_read_and_refusals	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_verified_files_repeat	local-integration	yes	yes
 tools/ci/tests/test_ci_advisory.py::test_archive_reader_requires_exact_members	fast-unit	yes	yes
 tools/ci/tests/test_ci_advisory.py::test_artifact_digest_and_attempt_binding	fast-unit	yes	yes
 tools/ci/tests/test_ci_advisory.py::test_authenticated_failure_survives_missing_job_and_artifact	fast-unit	yes	yes
diff --git a/tools/ci/external_call_policy.json b/tools/ci/external_call_policy.json
index ea459518d2fc9228650ba83394a27b3fde44b7d8..4822fd0fbd4af51cf7a7b27f950c30adb5fc7eb3 100644
--- a/tools/ci/external_call_policy.json
+++ b/tools/ci/external_call_policy.json
@@ -3,6 +3,11 @@
     {"boundary": ["packages/aitm-github/src/aitm_github/local_ready.py", "Ledger._open", "sqlite"], "reason": "Open only the existing operator-owned local readiness ledger for single-use reservation or read-only recovery."},
     {"boundary": ["tools/story_dashboard/dependency_map.py", "_render_dot", "process"], "reason": "Run only dot -Tsvg over generated layout input with a sixty-second timeout."}, {"boundary": ["tools/story_dashboard/dependency_map.py", "_stage_bundle", "filesystem"], "reason": "Write and read back the fixed three-file dependency bundle in private staging beside its target."}, {"boundary": ["packages/aitm-github/src/aitm_github/source.py", "_public_get", "http"], "reason": "Anonymous fixed-host GETs for the approved legacy inventory, with no redirect or write capability."}, {"boundary": ["packages/aitm-core/src/aitm_core/delivery/dispatch_ledger.py", "DispatchLedger.producer_database", "filesystem"], "reason": "Exclusively create, sync and verify the enrolled recorder file within the installed private ledger directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/delivery/dispatch_ledger.py", "DispatchLedger._open", "filesystem"], "reason": "Open only the installed owner's private hosted-dispatch directory and retained operation ledger."}, {"boundary": ["packages/aitm-core/src/aitm_core/delivery/dispatch_ledger.py", "DispatchLedger._open", "sqlite"], "reason": "Persist one hosted dispatch value and acknowledgment in the installed private synchronous ledger."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "launch_detached_codex_worker", "filesystem"], "reason": "Exclusively open a private readiness log beside the existing effort store."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "launch_detached_codex_worker", "process"], "reason": "Launch the selected optional Codex worker with the current interpreter and bounded arguments."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_codex.py", "_retained_bytes", "filesystem"], "reason": "Read metadata and bytes from the same exact authorized retained rollout descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_codex_restart.py", "_desktop_processes", "process"], "reason": "Read process IDs and executable paths for the qualified local macOS Desktop restart."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "_read", "filesystem"], "reason": "Check the identity and bounded bytes of the explicitly authorized retained file."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "_thread_path", "process"], "reason": "Use the selected Codex app-server to resolve a single authorized thread through read-only thread/read."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "_writer", "process"], "reason": "Check the selected GitHub SSH transport identity and authorized GitHub actor before protected receipt publication."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_watch.py", "_writer", "gh"], "reason": "Read the configured writer account and its repository push permission with the existing GitHub CLI identity."}, {"boundary": ["tools/ci/native_validation.py", "ReceiptFilesystem.read", "filesystem"], "reason": "Read the selected deferred request input or exact retained planning receipt."}, {"boundary": ["tools/ci/native_validation.py", "ReceiptFilesystem.write_once", "filesystem"], "reason": "Atomically publish immutable canonical deferred native evidence beside its story, preserving existing records on retry."}, {"boundary": ["tools/ci/coverage_site.py", "ReportFilesystem.publish", "filesystem"], "reason": "Create a fresh report root and its generated file pages without replacing an existing destination."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.search_first_parent_history", "git"], "reason": "Search the selected path and pinned revision for first-parent changes to the exact text count in native commit order."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.provision_recovery_export", "filesystem"], "reason": "Create the binding recovery export and its parents with ambient modes, allowing existing directories only for a stable retry."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.scoped_tree_path_names", "git"], "reason": "List the NUL-delimited names in a selected tree scope using the existing native ordering and error behavior."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.resolve_retained_ref", "git"], "reason": "Resolve a named retained Git ref and distinguish absence from other native failures."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_blob_object", "git"], "reason": "Read the exact blob bytes by the already-observed object ID without resolving the retained ref again."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.ensure_directory", "filesystem"], "reason": "Provision the exact setup directory with its parent already present and preserve existing directory modes on retry."}, {"boundary": ["tools/qualification/claude_agent_pilot.py", "_Transcripts.__init__", "filesystem"], "reason": "List direct project folders under the pinned Claude projects root to find the one transcript for the selected disposable pilot session without following links."}, {"boundary": ["tools/qualification/claude_agent_pilot.py", "_Transcripts.pin", "filesystem"], "reason": "Open the absolute Claude projects root from the filesystem root one no-follow directory at a time before dispatch."}, {"boundary": ["tools/qualification/claude_agent_pilot.py", "_Transcripts._open", "filesystem"], "reason": "Open the exact parent or child transcript under the pinned root with no-follow directory and file opens and require a regular file."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "_PilotProofFilesystem.read_owner_public", "filesystem"], "reason": "Read only the generated public companion for the selected isolated owner proof."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.hooks_directory", "git"], "reason": "Read the configured native hooks path for the selected worktree, preserving filesystem path bytes."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_head", "git"], "reason": "Resolve the selected worktree HEAD as a raw object identity without commit peeling."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.try_read_exact_ref", "git"], "reason": "Observe an exact local ref through native Git and return no value for an unsuccessful lookup."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.commit_tree_oid", "git"], "reason": "Resolve the exact pinned commit tree through the selected runtime with checked Git errors."}, {"boundary": ["tools/ci/verify_pr.py", "_ReceiptFilesystem.write", "filesystem"], "reason": "Publish only the trusted verifier's selected result receipt as exact UTF-8 text."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_remote_ref_records", "git"], "reason": "Read exact configured remote ref records with native Git exit and byte semantics for managed delivery."}, {"boundary": ["tools/ci/tia/working_tree_report.py", "WorkingTreeReportFilesystem.read", "filesystem"], "reason": "Read exact selected inventory and loaded selector bytes for the pinned working-tree report comparisons."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.read_utf8", "filesystem"], "reason": "Read the specified Core CLI draft or idea body as UTF-8 with universal newline handling."}, {"boundary": ["tools/ci/path_map.py", "_PathMapFilesystem.read_utf8", "filesystem"], "reason": "Read the exact map, compare or changed-path CLI input as UTF-8 with universal newlines."}, {"boundary": ["tools/story_dashboard/planning_checkout.py", "DashboardPlanningGit._run", "git"], "reason": "Fetch the exact origin planning branch into its existing tracking ref and resolve that ref for the dashboard."}, {"boundary": ["tools/story_dashboard/planning_checkout.py", "DashboardPlanningGit._run", "process"], "reason": "Run only the dashboard planning fetch or lookup with the current working directory, streams, and exit status."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/run_filesystem.py", "VerificationRunFilesystem.ensure_runs", "filesystem"], "reason": "Create the verification runs root and missing parents with the existing mode and existing-root behavior."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/run_filesystem.py", "VerificationRunFilesystem.create_run", "filesystem"], "reason": "Exclusively create the selected verification run directory with mode 0700."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/run_filesystem.py", "VerificationRunFilesystem.retain_manifest", "filesystem"], "reason": "Exclusively write exact capture manifest bytes and flush and sync them before the atomic verification receipt."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/pricing.py", "_InstalledRateResources.read", "filesystem"], "reason": "Read the exact bundled bytes for a validated date from the fixed Usage or Monitor rate-card resource directory."}, {"boundary": ["tools/ci/python_gate.py", "PythonGateFilesystem.read_input_text", "filesystem"], "reason": "Read selected Python gate JSON inputs with native text decoding for strict evidence parsing."}, {"boundary": ["tools/ci/python_gate.py", "PythonGateFilesystem.read_policy_bytes", "filesystem"], "reason": "Read exact selected base policy bytes for the Python gate identity digest."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem.read_prospective", "filesystem"], "reason": "Read bounded bytes from the exact selected local evidence leaf without following a symlink or blocking on a nonregular input."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/remote.py", "GitRemoteAdapter.read_default_head", "git"], "reason": "Resolve the configured remote URL and read its exact native HEAD symref advertisement."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.read_input_text", "filesystem"], "reason": "Read inputs with the default text encoding and universal newline handling."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.tree_path_names_under", "git"], "reason": "List the exact names below the selected directory in a pinned Git tree."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem.write_retained_review_file", "filesystem"], "reason": "Stage a retained capsule file in private review scratch with the native creation mode."}, {"boundary": ["tools/ci/ci_scheduled_shadow.py", "ScheduledShadowFilesystem.read", "filesystem"], "reason": "Read exact selected scheduled shadow phase receipt, trusted control and policy bytes."}, {"boundary": ["tools/ci/ci_scheduled_shadow.py", "ScheduledShadowFilesystem.write_receipt", "filesystem"], "reason": "Write the compact scheduled shadow receipt text to its selected output file."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.delivery_object_directory", "git"], "reason": "Read the original absolute Git object directory for the isolated scratch alternates file."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.initialize_bare_object_store", "git"], "reason": "Initialize a disposable bare Git object store with the source object format."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem.write_delivery_alternate", "filesystem"], "reason": "Write the source object directory to the disposable bare store alternates file."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.open_read_path", "filesystem"], "reason": "Open the exact owner-selected configuration path without following its leaf or requiring parent-directory read access; the caller validates ancestry and pins."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.create_readonly_executable_at", "filesystem"], "reason": "Exclusively stage the selected owner-only executable at mode 0500 through the pinned parent without following links."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.write_commit_object", "git"], "reason": "Store exact commit object bytes without changing refs."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.pack_transformation_objects", "git"], "reason": "Export objects reachable from the approved result with the exact prior target and reviewed source exclusions."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.import_object_pack", "git"], "reason": "Install a pack in the selected object store without modifying refs or the worktree index."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowMergeFetch.fetch_merge", "git"], "reason": "Fetch only the admitted pull request merge ref from origin without tags, preserving FETCH_HEAD."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowMergeFetch.fetch_merge", "process"], "reason": "Launch only the exact fast-shadow merge-ref Git fetch and surface native failure."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowEvidenceFilesystem.read", "filesystem"], "reason": "Read exact selected observer receipt and trusted policy bytes for fast-shadow validation."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowEvidenceFilesystem.write_receipt", "filesystem"], "reason": "Write the selected fast-shadow final receipt using the existing serialized text."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.compare_and_swap_refresh_pin", "git"], "reason": "Compare and swap an exact private refresh pin without dereferencing symbolic refs."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.publish_continuity", "git"], "reason": "Atomically verify, delete or advance the named continuity journal and its three anchored refs."}, {"boundary": ["tools/ci/tia/process.py", "UvRuntime.sync_locked_workspace", "process"], "reason": "Sync only the locked project in the selected CI workspace using its child environment and cwd, native configuration, inherited output and checked exit status."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_changed_path_records", "git"], "reason": "Read NUL-delimited changed path bytes for the exact pair without rename detection."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_ref_names", "git"], "reason": "Read names in the selected ref namespace in the native listing order."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.write_commit_with_parent", "git"], "reason": "Write the selected tree and exact message with a single parent without changing refs."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "PilotSourceGit.tracked_status", "git"], "reason": "Observe tracked porcelain status in the selected pilot source checkout without including untracked files."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "PilotSourceGit.tracked_status", "process"], "reason": "Bound the fixed native Git status subprocess to the existing ten-second source check."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "PilotSourceGit.head_tree", "git"], "reason": "Resolve HEAD and its exact tree in the selected pilot source checkout."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "PilotSourceGit.head_tree", "process"], "reason": "Bound the fixed native Git revision subprocess to the existing ten-second source check."}, {"boundary": ["tools/qualification/isolated_grok_pilot.py", "PilotSourceFilesystem.source_bytes", "filesystem"], "reason": "Read the exact selected runner and issuer source bytes for their independent SHA-256 bindings."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.is_tree", "git"], "reason": "Identify the literal native tree object without peeling tags."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_commit_object", "git"], "reason": "Read raw commit payload bytes for pinned delivery evidence without presentation formatting."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.reflog_rows", "git"], "reason": "Read the exact delivery ref reflog with original NUL framing and its selected history limit."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.first_parent_history", "git"], "reason": "Read only the native first-parent history from the selected delivery tip in newest-first order."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_worktree_records", "git"], "reason": "Read native registered worktree records without changing their NUL framing."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_index_status_records", "git"], "reason": "Read native index flags and names without changing their NUL framing."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_cached_and_untracked_names", "git"], "reason": "List cached and untracked entries, including ignored untracked names."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowWorkspaceFilesystem.prepare", "filesystem"], "reason": "Create only the selected fast-shadow source, fixture, receipt, home and temp directories in the private workspace."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowWorkspaceFilesystem.checkout_entries", "filesystem"], "reason": "Read exact materialized file and raw symlink bytes for Git blob verification without reading nonregular entries."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "FastShadowWorkspaceFilesystem.digest_entries", "filesystem"], "reason": "Read exact file and raw symlink bytes in native Path order for the fast-shadow source mutation digest."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryScratchFilesystem.create_nested_lane", "filesystem"], "reason": "Create the exact Core shard evidence lane and missing parents under the runner umask, refusing an existing lane."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.subtree_oid", "git"], "reason": "Resolve the exact directory coordinate in a pinned Git tree through the selected runtime."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.retain_ref_at_object", "git"], "reason": "Create a retention ref at the selected object and query its exact object after a native create refusal."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.is_shallow", "git"], "reason": "Determine whether native Git considers the selected planning repository shallow."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.resolve_commit_ref", "git"], "reason": "Resolve the selected code reference to its native commit object."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_tree_entries", "git"], "reason": "Read native tree entry records with the selected path scope and exact path bytes and modes."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.commit_header_parents", "git"], "reason": "Read the stored parent identities from the selected native commit header."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.history_with_parents", "git"], "reason": "Read ordered native planning ancestor and parent records."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_commit_message", "git"], "reason": "Read the exact native commit message bytes for planning validation."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryReceiptFilesystem.write_selection", "filesystem"], "reason": "Write the selected Core shard or category worker test IDs in the pytest argument-file format."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryScratchFilesystem.create", "filesystem"], "reason": "Provision the exact selected scratch, fixture, or worker directory in private mode without accepting a preexisting path."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryScratchFilesystem.prepare_cache_root", "filesystem"], "reason": "Establish the selected host cache hierarchy for private sweep scratch."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryReceiptFilesystem.read", "filesystem"], "reason": "Read the exact selected category evidence, Core duration or unit-floor collection receipt bytes."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryReceiptFilesystem.write", "filesystem"], "reason": "Write exact category plans, worker seals, results and Core shard plans to the selected evidence path."}, {"boundary": ["tools/ci/pytest_evidence.py", "PytestReceiptFilesystem.read", "filesystem"], "reason": "Read exact selected controller or worker receipt bytes for pytest reconciliation."}, {"boundary": ["tools/ci/pytest_evidence.py", "PytestReceiptFilesystem.write", "filesystem"], "reason": "Emit the exact UTF-8 pytest evidence or optional timing receipt at its selected path."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryCheckoutGit._capture", "git"], "reason": "Run the selected local Git command against the category source or copied checkout and preserve its output."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryCheckoutGit._capture", "process"], "reason": "Run the selected local Git command against the category source or copied checkout and preserve its output."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryCheckoutGit.clone", "git"], "reason": "Create the isolated sweep's local checkout with copied objects and no inherited working tree."}, {"boundary": ["tools/ci/category_sweep.py", "CategoryCheckoutGit.clone", "process"], "reason": "Create the isolated sweep's local checkout with copied objects and no inherited working tree."}, {"boundary": ["tools/ci/product_shards.py", "ProductShardFilesystem.make_lane", "filesystem"], "reason": "Create the exact selected lane directory and surface existing-destination failures."}, {"boundary": ["tools/ci/product_shards.py", "ProductShardFilesystem.prepare", "filesystem"], "reason": "Establish the selected observer, evidence and fixture directories."}, {"boundary": ["tools/ci/product_shards.py", "ProductShardFilesystem.write_receipt", "filesystem"], "reason": "Write the exact serialized test or timing evidence to its selected destination."}, {"boundary": ["tools/ci/product_shards.py", "ProductShardFilesystem.write_selection", "filesystem"], "reason": "Write the selected checkout test IDs in the pytest argument-file format."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.replay_revisions", "git"], "reason": "List the exact first-parent publication replay range using selected Git."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.commit_subject", "git"], "reason": "Read the selected Git commit subject for exact publication history."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.common_directory", "git"], "reason": "Discover the exact clone-common directory through the configured native Git runtime while preserving path bytes."}, {"boundary": ["tools/board_sync/blocked_by.py", "command", "process"], "reason": "Execute the selected PlanningGit command with its bounded native launcher. PlanningGit is the sole production caller."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.write_blob", "git"], "reason": "Write exact retained bytes to the configured native Git object store."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.read_blob", "git"], "reason": "Read native blob bytes addressed by a selected literal named ref."}, {"boundary": ["tools/ci/ci_incident.py", "NativeReplayFilesystem.read", "filesystem"], "reason": "Read exact bytes from the incident CLI operator-selected replay path using ordinary path resolution."}, {"boundary": ["tools/ci/macos_git_observer.py", "_run_marker", "process"], "reason": "Launch the fixed true executable to bracket the owned observation."}, {"boundary": ["tools/ci/macos_git_observer.py", "_pins", "filesystem"], "reason": "Bind runner executable identities to device, inode, and exact file bytes."}, {"boundary": ["tools/ci/macos_git_observer.py", "_run_pytest", "process"], "reason": "Launch serial pytest as the unprivileged owned process tree."}, {"boundary": ["tools/ci/macos_git_observer.py", "_trace", "process"], "reason": "Start the system Endpoint Security reader on the disposable hosted runner."}, {"boundary": ["tools/ci/category_worker_runtime.py", "NativeWorkerSupervisor.run", "process"], "reason": "Launch and supervise selected Python worker process groups through their exact arguments and log."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/pinned_inputs.py", "PinnedTree._read", "git"], "reason": "Usage PinnedTree selects and owns the offline Git invocation for exact immutable evidence reads."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/pinned_inputs.py", "PinnedTree._read", "process"], "reason": "Usage PinnedTree owns the bounded child process for those Git reads."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/pinned_inputs.py", "PinnedTree._read.read_pipe", "filesystem"], "reason": "Usage PinnedTree reads only its child pipe, bounded to the allowed reply size."}, {"boundary": ["tools/ci/github_transport.py", "run_bounded", "filesystem"], "reason": "GitHub transport owns bounded reads from the selected CLI child's output pipe."}, {"boundary": ["tools/ci/github_transport.py", "run_bounded", "process"], "reason": "GitHub transport owns launching the selected CLI binary with explicit credentials and limits."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._parent", "filesystem"], "reason": "Open and create directories relative to pinned no-follow descriptors."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._read_at", "filesystem"], "reason": "Own the no-follow descriptor read and stable file observations."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._replace", "filesystem"], "reason": "Publish the staged file with a same-directory atomic rename."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._verify_parent", "filesystem"], "reason": "Verify the staged write still names the pinned parent."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._visit", "filesystem"], "reason": "Enumerate a confined directory without following symlinks."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.materialize", "filesystem"], "reason": "Stage, sync, and publish workspace bytes without clobbering a create-only destination."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/process.py", "NativeVerificationProcess.start", "process"], "reason": "Core verification process adapter owns launching the selected executable and process group."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/process.py", "_RunningProcess._capture", "filesystem"], "reason": "Core verification process adapter owns bounded reads from its two child pipes."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/process.py", "_linux_group_empty", "filesystem"], "reason": "Core verification process adapter reads procfs to confirm that the pinned Linux group has no live members."}, {"boundary": ["tools/ci/tia/snapshot.py", "GitReader.run", "git"], "reason": "The TIA Git reader owns the bounded, offline invocation for its typed observations."}, {"boundary": ["tools/ci/path_map.py", "TrustedGit._read", "process"], "reason": "The trusted read-only Git adapter selects and launches host-authorized Git."}, {"boundary": ["tools/ci/path_map.py", "TrustedGit._read", "filesystem"], "reason": "The trusted Git adapter reads its bounded stdout process pipe."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.apply_transaction", "git"], "reason": "Serialize expected-old atomic updates to the selected Git runtime."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.common_directory", "git"], "reason": "Validate a literal ref and obtain the clone-common Git directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/refs.py", "GitRefAdapter.worktrees", "git"], "reason": "Read and decode NUL-framed Git worktree observations."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/containment_linux.py", "LinuxLane.probe", "filesystem"], "reason": "Linux sandbox adapter compares its own namespace identities and reads and writes only probe evidence in temporary storage."}, {"boundary": ["tools/ci/ci_bootstrap.py", "BootstrapArtifacts.__init__", "filesystem"], "reason": "Create the trusted runner artifact directory."}, {"boundary": ["tools/ci/ci_bootstrap.py", "BootstrapArtifacts.receipt", "filesystem"], "reason": "Publish a generated bootstrap receipt in runner scratch."}, {"boundary": ["tools/ci/ci_bootstrap.py", "BootstrapArtifacts.observer", "filesystem"], "reason": "Publish verified exact observer and policy bytes in runner scratch."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/remote.py", "GitRemoteAdapter.observe_ref", "git"], "reason": "Core Git transport validates the configured route and observes only the exact remote ref."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/remote.py", "GitRemoteAdapter.release_candidate", "git"], "reason": "Core Git transport removes a disposable candidate using its exact observed old value."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem._stage", "filesystem"], "reason": "Write, sync, and remove the staging file for durable state publication."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem._sync_directory", "filesystem"], "reason": "Sync the selected state directory after publication."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.append", "filesystem"], "reason": "Append and sync exact journal bytes under the caller\u2019s advisory lock."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.create", "filesystem"], "reason": "Publish complete state bytes without replacing a foreign destination."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.lock", "filesystem"], "reason": "Own the advisory lock descriptor at the caller\u2019s selected state path."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.read", "filesystem"], "reason": "Read exact bytes from the selected state path."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.replace", "filesystem"], "reason": "Atomically replace a clone-state record with staged durable bytes."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "_check_linux_acl", "filesystem"], "reason": "Read access and default ACL attributes from the selected Linux filesystem."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.descriptor_info", "filesystem"], "reason": "Observe metadata from the already-open private descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.open_directory", "filesystem"], "reason": "Open a private directory without following its leaf."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.open_lease", "filesystem"], "reason": "Open or exclusively create the lease relative to its pinned parent."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.lock_lease", "filesystem"], "reason": "Acquire the existing exclusive nonblocking writer lease."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.enforce_file_mode", "filesystem"], "reason": "Set the exact owner-only file mode for private payloads and executable launchers."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.sync", "filesystem"], "reason": "Synchronize private descriptors in caller-selected durability order."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.make_directory", "filesystem"], "reason": "Create private directories at mode 0700."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/capture.py", "NativeProcessCapture.run", "process"], "reason": "The Usage capture process adapter owns the selected child and bounded pipes."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/local_ipc.py", "NativeWakeTransport._reclaim", "filesystem"], "reason": "Reclaim an inactive pinned private UNIX socket with owner and identity checks."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/local_ipc.py", "NativeWakeTransport._retire", "filesystem"], "reason": "Retire only the private UNIX socket created by this listener."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/local_ipc.py", "NativeWakeTransport.listen", "filesystem"], "reason": "Bind and restrict the pinned UNIX socket before listening."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/local_ipc.py", "_read_frame", "filesystem"], "reason": "Read bounded bytes from the native IPC input descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/local_ipc.py", "_socket_entry", "filesystem"], "reason": "Verify the private UNIX socket through its pinned parent and path identity."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sqlite_storage.py", "SQLiteStorage.open", "sqlite"], "reason": "Open the selected existing, read-only or create SQLite database and configure the storage profile."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sqlite_storage.py", "SQLiteStorage.memory", "sqlite"], "reason": "Construct an in-memory SQLite schema reference without opening the durable database."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/filesystem.py", "PortableEffortFilesystem.load_bytes", "filesystem"], "reason": "Read exact bytes from an approved legacy Usage export file with ordinary host path semantics."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/filesystem.py", "WindowsEffortFilesystem._observe", "filesystem"], "reason": "Check exact Windows entry spelling and observed ancestry for portable effort inputs."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/filesystem.py", "WindowsEffortFilesystem.read_bounded", "filesystem"], "reason": "Check Windows file identity and capture bounded binary bytes from the opened portable effort input."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/remote.py", "GitRemoteAdapter.push_with_lease", "git"], "reason": "Resolve the configured remote's literal Git endpoint for an exact leased push."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/usage_launcher.py", "NativeUsageLauncher._probe", "process"], "reason": "Run the exact installed Python or console probe with its isolated environment and timeout."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/usage_launcher.py", "NativeUsageLauncher.start_child", "process"], "reason": "Start the verified service registration command as an owned child."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/usage_launcher.py", "NativeUsageLauncher.start_owner", "process"], "reason": "Launch the portable service owner with only its selected inherited lease descriptor."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/managed_files.py", "PosixManagedFiles._snapshot_at", "filesystem"], "reason": "Observe a regular file and its exact bytes from a no-follow descriptor."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/managed_files.py", "PosixManagedFiles._stage", "filesystem"], "reason": "Write, chmod and sync a temporary file in the pinned parent."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/managed_files.py", "PosixManagedFiles.backup", "filesystem"], "reason": "Retain the original inode and sync its backup directory entry."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/managed_files.py", "PosixManagedFiles.publish", "filesystem"], "reason": "Publish observed replacement or create-only bytes in a pinned parent and sync its directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/managed_files.py", "PosixManagedFiles.stage_directory", "filesystem"], "reason": "Create a private runtime directory relative to its pinned parent."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.lock_at", "filesystem"], "reason": "Open and verify the advisory lock relative to the caller's pinned state directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/cache_filesystem.py", "PosixCacheFilesystem.copy_installer", "filesystem"], "reason": "Copy the qualified installer cache tree with its links."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/cache_filesystem.py", "PosixCacheFilesystem.discard", "filesystem"], "reason": "Remove an unpublished cache staging directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/cache_filesystem.py", "PosixCacheFilesystem.installer_inventory", "filesystem"], "reason": "Observe exact installer cache file and link metadata."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/cache_filesystem.py", "PosixCacheFilesystem.inventory", "filesystem"], "reason": "Observe exact installed environment file and link metadata."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/cache_filesystem.py", "PosixCacheFilesystem.relocate_installer", "filesystem"], "reason": "Preserve qualified internal links when publishing a cache directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.directory_entry_identity", "filesystem"], "reason": "Observe an exact private directory entry without following a link through its pinned parent for restore rollback."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/client_runtime.py", "NativeClientLauncher.start", "process"], "reason": "Launch and reap the explicitly selected client with private stdio and a replacement environment."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/client_runtime.py", "SshOwnerProof.create_key", "process"], "reason": "Create only the disposable isolated qualification Ed25519 owner key."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/client_runtime.py", "SshOwnerProof.sign", "process"], "reason": "Sign isolated qualification proposals under the fixed SSH namespace."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/client_runtime.py", "SshOwnerProof.verify", "process"], "reason": "Verify only the configured principal and fixed qualification SSH namespace."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/client_runtime.py", "SshOwnerProof.verify", "filesystem"], "reason": "Materialize and recheck only private throwaway files for the SSH verifier."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "NativeProcessObserver.reference_domain", "filesystem"], "reason": "Bind Linux process references to the observed boot and PID and time namespaces."}, {"boundary": ["packages/aitm-core/src/aitm_core/setup/hooks.py", "NativeHookRunner.run", "process"], "reason": "Own the configured chained hook launch and the shell retry for an unrecognized executable format."}, {"boundary": ["tools/ci/linux_git_observer.py", "GitProcessObserver.git_fact", "process"], "reason": "Run the selected Git binary for independently bound source and runtime facts."}, {"boundary": ["tools/ci/linux_git_observer.py", "GitProcessObserver.trace", "process"], "reason": "Run the unprivileged Linux exec observer for one explicit serial pytest command."}, {"boundary": ["tools/ci/linux_git_observer.py", "GitProcessObserver.write", "filesystem"], "reason": "Publish only the normalized Git observation receipt."}, {"boundary": ["tools/ci/linux_git_observer.py", "TraceFiles.ledger", "filesystem"], "reason": "Read the private pytest phase ledger from the observer workspace."}, {"boundary": ["tools/ci/linux_git_observer.py", "TraceFiles.processes", "filesystem"], "reason": "Read bounded process trace facts from the private observer workspace."}, {"boundary": ["tools/ci/linux_git_phases.py", "PhaseObserver.finish", "filesystem"], "reason": "Finalize the private serial pytest phase ledger."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_publication.py", "GitReceiptPublisher._run", "git"], "reason": "Usage receipt publication owns the selected Git runtime and bounded transport launch."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_publication.py", "GitReceiptPublisher._run", "process"], "reason": "Usage receipt publication owns the selected Git runtime and bounded transport launch."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "GitRuntime._launch", "process"], "reason": "Core Git runtime owns native process launches for repository operations and isolated patch replay."}, {"boundary": ["tools/board_sync/blocked_by.py", "PlanningGit.fetch", "git"], "reason": "Board planning Git adapter fetches an explicit planning ref and pins FETCH_HEAD."}, {"boundary": ["tools/board_sync/blocked_by.py", "PlanningGit.tree", "git"], "reason": "Board planning Git adapter inventories the pinned planning paths."}, {"boundary": ["tools/board_sync/blocked_by.py", "PlanningGit.read", "git"], "reason": "Board planning Git adapter reads a selected regular pinned blob."}, {"boundary": ["tools/story_dashboard/evidence.py", "_Git.run", "process"], "reason": "Dashboard evidence Git adapter owns the selected offline process."}, {"boundary": ["tools/story_dashboard/snapshot.py", "GitCheckoutDiscovery.inside_repo", "process"], "reason": "Dashboard Git discovery adapter checks local checkout identity without fetching."}, {"boundary": ["tools/story_dashboard/snapshot.py", "GitCheckoutDiscovery.linked_worktrees", "process"], "reason": "Dashboard Git discovery adapter enumerates local linked checkout roots."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.open_read_at", "filesystem"], "reason": "Open an existing private file relative to its pinned parent."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.create_file_at", "filesystem"], "reason": "Exclusively create a private payload or executable relative to its pinned parent."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.entry_info", "filesystem"], "reason": "Observe one leaf entry under an already pinned private directory without following it."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.make_directory_at", "filesystem"], "reason": "Create one private mode-0700 child under a pinned directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.replace_entry_at", "filesystem"], "reason": "Atomically replace a caller-validated leaf in the same pinned private directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.unlink_entry_at", "filesystem"], "reason": "Retire or clean up one owned leaf in the selected pinned private directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.list_entries", "filesystem"], "reason": "Enumerate entries through the selected pinned private directory descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.publication_lock", "filesystem"], "reason": "Acquire and release the blocking publication mutex on a pinned private directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py", "PosixTranscriptDirectory.open_anchor", "filesystem"], "reason": "Open only the selected POSIX directory anchor without following links."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py", "PosixTranscriptDirectory.open_child", "filesystem"], "reason": "Open one exact native child directory relative to its already-open parent."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py", "PosixTranscriptDirectory.descriptor_info", "filesystem"], "reason": "Observe identity and timestamps through the selected directory descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py", "PosixTranscriptDirectory.entry_info", "filesystem"], "reason": "Read one leaf metadata record without following links from the selected directory."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py", "PosixTranscriptDirectory.scan", "filesystem"], "reason": "Enumerate exact native entries lazily through the pinned directory descriptor."}, {"boundary": ["tools/ci/windows_debug_process.py", "DebugTree.run", "process"], "reason": "Launch and drain the privately owned Windows debug tree."}, {"boundary": ["tools/ci/windows_git_observer.py", "WindowsRuntimes.fact", "process"], "reason": "Read candidate and version facts from the selected Windows Git runtime."}, {"boundary": ["tools/ci/windows_git_observer.py", "WindowsRuntimes.receipt", "filesystem"], "reason": "Write the normalized Windows Git observation receipt."}, {"boundary": ["tools/ci/windows_git_observer.py", "WindowsRuntimes.rejected", "filesystem"], "reason": "Read the private refused-launch calibration receipt."}, {"boundary": ["tools/ci/linux_git_observer.py", "GitProcessObserver._executable_stamp", "filesystem"], "reason": "Stamp each exact selected or declared helper executable with its regular-file identity and SHA-256 before and after observation."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.entry_link_at", "filesystem"], "reason": "Observe the exact link target through its pinned private parent without following it."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.__post_init__", "git"], "reason": "Core repository adapter validates the literal branch and reads object format and common-directory identity through its selected Git runtime."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sqlite_storage.py", "SQLiteStorage.copy_snapshot", "sqlite"], "reason": "Open the already-created backup target and copy the fixed SQLite snapshot."}, {"boundary": ["tools/ci/verify_pr.py", "GhAttestation._command", "gh"], "reason": "Select the pinned GitHub CLI for signed bundle verification using the bounded process adapter."}, {"boundary": ["tools/ci/verify_pr.py", "GhAttestation.verify", "filesystem"], "reason": "Stage exact subject and Sigstore bundle bytes in a private temporary directory for verification."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/sources/transcript_snapshot.py", "PosixTranscriptSnapshotFilesystem.open_file", "filesystem"], "reason": "Open the selected native transcript through its pinned parent without following links."}, {"boundary": ["tools/ci/file_check_filesystem.py", "FileCheckFilesystem._directory", "filesystem"], "reason": "Pin and verify parent descriptors for confined tracked-file reads."}, {"boundary": ["tools/ci/file_check_filesystem.py", "FileCheckFilesystem._regular_info", "filesystem"], "reason": "Check the exact tracked name and inspect its type without following links."}, {"boundary": ["tools/ci/file_check_filesystem.py", "FileCheckFilesystem._require_exact", "filesystem"], "reason": "Discover directory entry names for exact spelling."}, {"boundary": ["tools/ci/file_check_filesystem.py", "FileCheckFilesystem.markdown_workspace", "filesystem"], "reason": "Stage exact tracked Markdown bytes in runner-owned scratch."}, {"boundary": ["tools/ci/file_check_filesystem.py", "FileCheckFilesystem.read_regular", "filesystem"], "reason": "Read stable regular files from a confined parent descriptor."}, {"boundary": ["tools/ci/tia/filesystem.py", "SnapshotFilesystem.checked_tree", "filesystem"], "reason": "Open the pinned root for a TIA filesystem observation."}, {"boundary": ["tools/ci/tia/filesystem.py", "SnapshotFilesystem.freeze", "filesystem"], "reason": "Materialize validated snapshot files and relative links in private scratch."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree._directory", "filesystem"], "reason": "Traverse TIA source directories by pinned no-follow descriptors."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree._names", "filesystem"], "reason": "Enumerate exact entry spellings in observed TIA directories."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree._stat", "filesystem"], "reason": "Inspect a TIA directory entry relative to its parent without following links."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree.catalog", "filesystem"], "reason": "Verify exact observed membership of a confined TIA tree."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree.check_root", "filesystem"], "reason": "Detect replacement of the TIA root pathname while its descriptor is pinned."}, {"boundary": ["tools/ci/tia/filesystem.py", "_CheckedTree.read", "filesystem"], "reason": "Capture exact regular contents and uninterpreted symlink bytes."}, {"boundary": ["tools/ci/tia/filesystem.py", "_Copy.verify", "filesystem"], "reason": "Verify the materialized private snapshot tree and recorded contents."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem._artifact", "filesystem"], "reason": "Observe the exact type and name of an output artifact relative to its validated directory."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem._check_directory", "filesystem"], "reason": "Revalidate the pinned dashboard output directory before publication."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem._stage", "filesystem"], "reason": "Create and sync a same-directory temporary output."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem._unlink", "filesystem"], "reason": "Remove temporary and rolled-back output names relative to the pinned directory."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem.publish", "filesystem"], "reason": "Stage complete dashboard outputs and publish via directory-relative atomic replacements."}, {"boundary": ["tools/story_dashboard/filesystem.py", "DashboardFilesystem.load_utf8", "filesystem"], "reason": "Read dashboard templates and operator-selected inputs as UTF-8."}, {"boundary": ["tools/ci/tia/filesystem.py", "SnapshotFilesystem.probe_capabilities", "filesystem"], "reason": "Qualify owner-only modes and no-follow on private TIA scratch."}, {"boundary": ["tools/ci/tia/filesystem.py", "SnapshotFilesystem._probe_exclusive_rename", "filesystem"], "reason": "Prove native no-clobber and successful exclusive rename in private TIA scratch."}, {"boundary": ["tools/ci/tia/filesystem.py", "SnapshotFilesystem.read_verified", "filesystem"], "reason": "Bind exact regular control bytes to the verified materialized root descriptor and manifest."}, {"boundary": ["tools/ci/tia/snapshot.py", "GitReader._run_git", "process"], "reason": "Launch the selected bounded offline Git process and wait within its single deadline."}, {"boundary": ["tools/ci/tia/snapshot.py", "GitReader._run_git", "filesystem"], "reason": "Drain the selected Git stdout and stderr pipe descriptors within one byte budget."}, {"boundary": ["tools/ci/tia/runtime_filesystem.py", "RuntimeFilesystem.create_runtime", "filesystem"], "reason": "Allocate the private runtime directory beneath the selected scratch root."}, {"boundary": ["tools/ci/tia/runtime_filesystem.py", "RuntimeFilesystem.link_pytest_caches", "filesystem"], "reason": "Keep nested pytest cache writes outside the frozen source, preserving existing captured entries."}, {"boundary": ["tools/ci/tia/runtime_filesystem.py", "RuntimeFilesystem.stage_observer", "filesystem"], "reason": "Exclusively stage manifest-verified observer bytes relative to the bound private runtime descriptor."}, {"boundary": ["tools/ci/tia/runtime_filesystem.py", "RuntimeFilesystem.start_invocation", "filesystem"], "reason": "Create a private pytest task beneath the no-follow runtime descriptor and record its identity."}, {"boundary": ["tools/ci/tia/runtime_filesystem.py", "RuntimeFilesystem._read_regular", "filesystem"], "reason": "Verify the selected runtime directory and read only a stable regular observer or receipt."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem._chmod_directories", "filesystem"], "reason": "Seal or release only pinned bundle directory descriptors."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem.create_capture", "filesystem"], "reason": "Allocate the private bundle and its independent source directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem._require_entry", "filesystem"], "reason": "Verify exact no-follow entry identity under the held bundle descriptor."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem._remove_contents", "filesystem"], "reason": "Remove observed contents recursively through held bundle directory descriptors."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem.discard", "filesystem"], "reason": "Remove the selected private bundle after reopening its directories."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "PosixBundleFilesystem.write", "filesystem"], "reason": "Create independent bundle bytes and set the mode through the opened descriptor."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "_Reader._entries", "filesystem"], "reason": "Inspect the confined bundle inventory with no symbolic traversal."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "_Reader.info", "filesystem"], "reason": "Read the pinned bundle root mode and link count."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/bundle_filesystem.py", "_Reader.names", "filesystem"], "reason": "Enumerate immediate entries of the pinned bundle directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._directory_at", "filesystem"], "reason": "Open and create directories relative to pinned no-follow descriptors."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._open_root", "filesystem"], "reason": "Open a selected confined filesystem root without following symlinks."}, {"boundary": ["tools/ci/pytest_launcher.py", "PytestRuntime._run_command", "process"], "reason": "Launch collection and test phases with an explicitly selected Python, observer, and scoped pytest options."}, {"boundary": ["tools/ci/tia/process.py", "UvRuntime._invoke", "process"], "reason": "Execute only the selected uv CLI for TIA cache discovery and locked snapshot preparation."}, {"boundary": ["tools/ci/gh_release.py", "GhReleaseBootstrap.install", "filesystem"], "reason": "Install only the checksum-pinned GitHub CLI executable into private runner scratch."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.create_directory", "filesystem"], "reason": "Reserve an exclusive named directory for a sync recovery export."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/state_filesystem.py", "PosixStateFilesystem.remove", "filesystem"], "reason": "Remove an acknowledged sync receipt and sync its directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/containment_macos.py", "MacOSLane._native_probe", "filesystem"], "reason": "The macOS containment adapter creates and reads the bounded local capability fixture."}, {"boundary": ["packages/aitm-core/src/aitm_core/verification/containment_macos.py", "MacOSLane._native_probe", "process"], "reason": "The macOS containment adapter probes the selected sandbox helper on this host."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.stage_claim", "filesystem"], "reason": "Durably stage exact private binding claim bytes in the selected confined workspace."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.finish_claim", "filesystem"], "reason": "Publish verified completed binding claims without clobbering a winner, then remove the pending entry."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.list_binding_records", "filesystem"], "reason": "Enumerate immediate binding record names from the confined clone-state directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem._staged", "filesystem"], "reason": "Write, sync and clean up private staging bytes in the already pinned workspace parent."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.has_entry", "filesystem"], "reason": "Observe only the pending entry metadata without opening its contents."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem.remove_directory_at", "filesystem"], "reason": "Remove only an empty exact leaf under a caller-pinned private staging directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/index/storage.py", "open_index", "sqlite"], "reason": "The Core index adapter owns opening a checked persisted SQLite database."}, {"boundary": ["packages/aitm-core/src/aitm_core/index/storage.py", "SqliteIndex.exact", "sqlite"], "reason": "The Core index adapter owns the in-memory SQLite projection for an exact read."}, {"boundary": ["packages/aitm-core/src/aitm_core/index/storage.py", "active_index", "filesystem"], "reason": "The Core index adapter reads its logical generation pointer."}, {"boundary": ["packages/aitm-core/src/aitm_core/index/storage.py", "_publish_generation", "filesystem"], "reason": "The Core index adapter stages and atomically publishes only its generation pointer."}, {"boundary": ["packages/aitm-core/src/aitm_core/index/storage.py", "SqliteIndex.replace", "filesystem"], "reason": "The Core index adapter creates only its local database parent before replacement."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_watch.py", "_LinuxWakePipe.notify", "filesystem"], "reason": "The Linux watcher adapter wakes the poll loop through its own pipe."}, {"boundary": ["tools/ci/file_checks.py", "LinterCli._run", "process"], "reason": "Launch the explicitly selected Markdown or YAML executable and preserve its exit and streamed diagnostics."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "_linux_context", "filesystem"], "reason": "NativeProcessObserver reads the caller's PID and time namespace identities from procfs."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "_linux_executable", "filesystem"], "reason": "NativeProcessObserver resolves the executable through the pinned process directory and checks its filesystem identity."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "_linux_hop", "filesystem"], "reason": "NativeProcessObserver compares the pinned process namespaces with the caller's namespaces."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "_linux_observation", "filesystem"], "reason": "NativeProcessObserver verifies the procfs PID namespace and pins the observed process directory without following links."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/process_identity.py", "_read_proc", "filesystem"], "reason": "NativeProcessObserver reads process stat and status without following links relative to the pinned process directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/workspace_filesystem.py", "PosixWorkspaceFilesystem.replace_binding", "filesystem"], "reason": "Atomically replace exact binding bytes and sync the selected pinned clone-state directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.create_empty_root", "git"], "reason": "Create an empty tree and parentless commit through the selected Git runtime without updating refs."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.create_commit", "git"], "reason": "Create and verify the Git tree through a private index, then write the unreferenced commit against its exact parent."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.parent", "git"], "reason": "Read the exact single parent of a pinned Git commit through the selected runtime."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_blobs", "git"], "reason": "Read exact tree-relative Git objects through the selected runtime's batch protocol."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.record_origin", "git"], "reason": "Read the last Git commit that changed a path at the selected immutable revision."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.tip", "git"], "reason": "Resolve the direct planning branch to its pinned Git commit and tree."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_watch.py", "_Linux.enroll", "filesystem"], "reason": "The selected Linux watcher enumerates native child directories relative to its pinned enrollment descriptor."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_watch.py", "_Linux.read", "filesystem"], "reason": "The selected Linux watcher drains bounded native inotify records from its own descriptor."}, {"boundary": ["tools/ci/ci_incident.py", "DirectorySink.__call__", "filesystem"], "reason": "The selected operator warning sink stages exact warning bytes, replaces the warning, syncs the directory, and reads back the persisted digest."}, {"boundary": ["tools/ci/ci_incident.py", "DirectorySink.ensure_private", "filesystem"], "reason": "The selected operator warning sink owns establishment and validation of the private destination directory."}, {"boundary": ["tools/ci/ci_incident.py", "DirectorySink.matches", "filesystem"], "reason": "The selected operator warning sink verifies the persisted warning bytes against the acknowledged digest."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.validate_ref_name", "git"], "reason": "Validate the native spelling of a proposed Git ref through the selected runtime."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.is_commit", "git"], "reason": "Read the exact native object kind through the selected Git runtime without peeling tags."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.has_regular_blob", "git"], "reason": "Identify the exact regular blob entry at a literal path in a pinned Git tree."}, {"boundary": ["tools/ci/linux_git_observer.py", "TraceFiles.verify_r02_image", "filesystem"], "reason": "Verify exact bytes and identity of the private R02 hook after tracing its execution."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_publication.py", "GitReceiptPublisher._read_origin_config", "filesystem"], "reason": "Read only the selected Git config pipe, capped at the maximum admissible serialized records and one overflow byte."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/effort/session_publication.py", "GitReceiptPublisher._read_origin_config", "process"], "reason": "Run and reap the selected Git config child within the shared local origin probe deadline."}, {"boundary": ["tools/ci/ci_incident_sqlite.py", "IncidentSQLite.transaction", "sqlite"], "reason": "The standalone CI incident SQLite adapter owns durable immediate transactions and native connection cleanup."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_exact_ref", "git"], "reason": "Read one exact Git ref with the selected runtime and preserve native symbolic target resolution and failures."}, {"boundary": ["packages/aitm-usage/src/aitm_usage/host_fs.py", "PrivateFilesystem._open_directory_at", "filesystem"], "reason": "Pin a named child directory without following links while holding its parent descriptor."}, {"boundary": ["tools/ci/coverage_runtime.py", "CoverageRuntime.write_report", "process"], "reason": "Run the selected Coverage.py combine and JSON commands with the exact shard inputs and target data file."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "NativeSSHSignatureVerifier.verify", "filesystem"], "reason": "The selected SSH verifier stages the supplied signer and detached signature in private temporary custody."}, {"boundary": ["tools/ci/ci_fast_story_shadow.py", "NativeSSHSignatureVerifier.verify", "process"], "reason": "The selected SSH verifier passes exact manifest bytes to the absolute native verifier and owns its captured output."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.worktree_coordinates", "git"], "reason": "Discover the exact native worktree root and worktree-private Git directory."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.tree_path_names", "git"], "reason": "Read tracked path names from the exact pinned native Git tree."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.has_complete_history_objects", "git"], "reason": "Check local candidate object connectivity without lazy fetch or commit-graph substitution before reusing validated history."}, {"boundary": ["packages/aitm-core/src/aitm_core/store/objects.py", "Repository.read_history_commits", "git"], "reason": "Read bounded groups of literal commit headers and tree coordinates using the selected native runtime without replacement objects or lazy fetch."}],
   "runner": [
+    {"site": ["tools/qualification/adoption_launcher.py", "dispatch", "process", "0989b94f4def1995aeee5c522d062b2e883371892eb6c278a0d52dd735c1dcfa"], "reason": "Re-execute only the verified private interpreter with isolated flags and fixed qualification script."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_launcher", "filesystem", "24f61104937cade5558f5920dc1082ebabbbb8bee7ad90e9e860bd0b6f4e4a29"], "reason": "Read private interpreter and launcher bytes for the fixed adoption pins."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_launcher", "filesystem", "f4ed1e58e0ead9b0774f3d76edbb3afd33bca2d5883a4e165f636df1999f5bfe"], "reason": "Read private interpreter and launcher bytes for the fixed adoption pins."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_packages", "filesystem", "989f36a27ae6f7c93df7923a2b09e842135648541d0302129a1ba3cd3814d0d9"], "reason": "Compare reviewed wheel and installed package bytes before import."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_packages", "filesystem", "d27f944cc07ed43e113f67faa7431c18454c4a9beb4471bd10235f09a48903d5"], "reason": "Compare reviewed wheel and installed package bytes before import."},
     {"site": ["packages/aitm-core/src/aitm_core/cli/local_checks.py", "_load", "filesystem", "f35916bc21a833a57a0dd89398b2dab5479cd1f3ef04b46f456d03ce95b67eac"], "reason": "Read only an explicitly selected private local check profile or acknowledgement file outside Git."},
     {"site": ["packages/aitm-core/src/aitm_core/local_checks/runner.py", "_preflight", "git", "a5e82261cb11cac475b458aa3685dd9a5b6f59c461598b2dfe300ad166f87255"], "reason": "Reject ignored and untracked checkout inputs before and after the check."},
     {"site": ["packages/aitm-core/src/aitm_core/local_checks/runner.py", "_preflight", "filesystem", "185e9bffab3f9bb720a4611fef0eef94ed66b7ac02a8a07e79334a1019ea10ee"], "reason": "Verify the literal policy and digest in the selected checkout."},
diff --git a/tools/ci/tests/test_adoption_launcher.py b/tools/ci/tests/test_adoption_launcher.py
new file mode 100644
index 0000000000000000000000000000000000000000..d2c06adb8e6698002ad081f3680aa7c74f0b56e6
--- /dev/null
+++ b/tools/ci/tests/test_adoption_launcher.py
@@ -0,0 +1,198 @@
+"""Small independent launch fixtures. Never execute the fake interpreter."""
+
+import sys
+from hashlib import sha256
+from pathlib import Path
+from types import SimpleNamespace
+from zipfile import ZipFile
+
+import pytest
+
+from tools.qualification import adoption_launcher as guard
+
+
+def example(*, draft_issuer=None, plan_entry_issuer=None, projection_reader=None):
+    print("inventory")
+    return 0
+
+
+def test_keyword_contract():
+    guard.check_ports(example)
+
+    def positional(draft_issuer=None, /, **kwargs):
+        pass
+
+    for invalid in (
+        lambda: None,
+        lambda **kwargs: None,
+        positional,
+        lambda draft_issuer=None, plan_entry_issuer=None: None,
+        lambda draft_issuer=None, projection_reader=None: None,
+        lambda plan_entry_issuer=None, projection_reader=None: None,
+        lambda draft_issuer, projection_reader=None, plan_entry_issuer=None: None,
+        lambda other, draft_issuer=None, projection_reader=None, plan_entry_issuer=None: (
+            None
+        ),
+    ):
+        with pytest.raises(ValueError, match="interface"):
+            guard.check_ports(invalid)
+
+
+def test_single_read_and_refusals(monkeypatch):
+    calls = []
+    original = sys.argv
+
+    def read():
+        calls.append(tuple(sys.argv))
+        return example()
+
+    monkeypatch.setattr(guard, "RESULT", sha256(b"inventory\n").hexdigest())
+    receipt = guard.read_once(read)
+    assert receipt == guard.RESULT
+    assert sys.argv is original
+    assert calls == [
+        (
+            "aitm",
+            "--json",
+            "migrate",
+            "v0",
+            "--dry-run",
+            "--tip",
+            "1ceffa1bd4215a40455e4c72bb43c75fa1520b32",
+            "--planning-branch",
+            "planning",
+            "--default-branch",
+            "trunk",
+        )
+    ]
+    for failure in (lambda: 1, lambda: 0):
+        with pytest.raises(ValueError, match="read"):
+            guard.read_once(failure)
+    assert sys.argv is original
+
+
+def test_import_origin():
+    site = Path("/venv/lib/python3.13/site-packages")
+    name = "aitm_core/cli/app.py"
+
+    def check(file):
+        guard.check_origins(
+            {"aitm_core.cli.app": SimpleNamespace(__file__=str(file))}, site, {name}
+        )
+
+    check(site / name)
+    for wrong in (
+        Path("/other") / name,
+        site / "other.py",
+        site / "aitm_core/wrong.py",
+    ):
+        with pytest.raises(ValueError, match="import"):
+            check(wrong)
+
+
+def test_isolation_flags(monkeypatch):
+    monkeypatch.setattr(sys, "pycache_prefix", None)
+    with pytest.raises(ValueError, match="isolation"):
+        guard.check_isolation()
+
+
+@pytest.fixture
+def installation(tmp_path, monkeypatch):
+    root = tmp_path.resolve()
+    bin_dir = root / "bin"
+    bin_dir.mkdir()
+    python = bin_dir / "python"
+    python.write_bytes(b"python")
+    python.chmod(0o700)
+    launcher = bin_dir / "aitm"
+    launcher.write_bytes(f"#!{python}\n".encode() + b"launch")
+    launcher.chmod(0o700)
+    monkeypatch.setattr(guard, "PYTHON", sha256(b"python").hexdigest())
+    monkeypatch.setattr(guard, "LAUNCHER", sha256(b"launch").hexdigest())
+    pkg = root / "lib/python3.13/site-packages/aitm_core"
+    pkg.mkdir(parents=True)
+    (pkg / "__init__.py").write_bytes(b"content")
+    wheel = root / "aitm_core-0.whl"
+    with ZipFile(wheel, "w") as archive:
+        archive.writestr("aitm_core/__init__.py", b"content")
+    monkeypatch.setattr(
+        guard, "WHEELS", {wheel.name: sha256(wheel.read_bytes()).hexdigest()}
+    )
+    return root, pkg
+
+
+def test_verified_files_repeat(installation):
+    root, pkg = installation
+    (pkg / "__pycache__").mkdir()
+    (pkg / "__pycache__/ignored.pyc").write_bytes(b"ignored")
+    assert guard.verify_packages(pkg.parent, root) == {"aitm_core/__init__.py"}
+    assert guard.verify_launcher(root) == guard.verify_launcher(root)
+
+
+def test_refuse_before_dispatch(installation, monkeypatch):
+    root, pkg = installation
+    monkeypatch.setattr(guard, "check_isolation", lambda: None)
+    monkeypatch.setattr(
+        guard, "dispatch", lambda *args: pytest.fail("unexpected dispatch")
+    )
+
+    def refused(reason):
+        with pytest.raises(ValueError, match=reason):
+            guard.qualify(root, root)
+
+    for path, reason in (
+        (root / "bin/python", "interpreter"),
+        (root / "bin/aitm", "launcher"),
+        (root / "aitm_core-0.whl", "wheel"),
+        (pkg / "__init__.py", "payload"),
+    ):
+        raw = path.read_bytes()
+        path.write_bytes(raw + b"changed")
+        refused(reason)
+        path.write_bytes(raw)
+    extra = pkg / "unreviewed.pyc"
+    extra.touch()
+    refused("payload")
+    extra.unlink()
+    original = pkg / "__init__.py"
+    original.unlink()
+    refused("payload")
+    original.symlink_to(root / "bin/python")
+    refused("payload")
+
+
+def test_selected_process_is_explicit(monkeypatch):
+    root = Path("/selection")
+    seen = []
+
+    def observe(executable, args):
+        seen.append((executable, args))
+        raise SystemExit
+
+    monkeypatch.setattr(guard.os, "execv", observe)
+    with pytest.raises(SystemExit):
+        guard.dispatch(root, Path("/wheels"), None, set())
+    ((executable, args),) = seen
+    assert executable == root / "bin/python"
+    assert args[:6] == [
+        str(executable),
+        "-I",
+        "-S",
+        "-B",
+        "-X",
+        "pycache_prefix=/dev/null",
+    ]
+    assert args[-3:] == [str(root), "/wheels", "--selected"]
+
+
+def test_shadow_refused_before_import(monkeypatch):
+    monkeypatch.setattr(sys, "executable", "/selection/bin/python")
+    monkeypatch.setattr(sys, "path", sys.path.copy())
+    monkeypatch.setattr(
+        guard, "find_spec", lambda name: SimpleNamespace(origin="/wrong")
+    )
+    monkeypatch.setattr(
+        guard, "import_module", lambda name: pytest.fail("shadow loaded")
+    )
+    with pytest.raises(ValueError, match="import"):
+        guard.dispatch(Path("/selection"), Path("/wheels"), Path("/site"), set())
diff --git a/tools/qualification/adoption_launcher.py b/tools/qualification/adoption_launcher.py
new file mode 100644
index 0000000000000000000000000000000000000000..e41314100bb065312416e0ff8f16e2373af09b0f
--- /dev/null
+++ b/tools/qualification/adoption_launcher.py
@@ -0,0 +1,250 @@
+"""Qualify one reviewed private installation for a disconnected adoption read."""
+
+import inspect
+import io
+import json
+import os
+import sys
+from contextlib import redirect_stdout
+from hashlib import sha256
+from importlib import import_module
+from importlib.util import find_spec
+from pathlib import Path
+from zipfile import ZipFile
+
+BUILD = "d948ddf54473c4339650adbe1e22c1791306191a"
+PYTHON = "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a"
+LAUNCHER = "f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4"
+WHEELS = {
+    "aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14",
+    "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa",
+}
+TIP = "1ceffa1bd4215a40455e4c72bb43c75fa1520b32"
+RESULT = "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb"
+PORTS = ("draft_issuer", "plan_entry_issuer", "projection_reader")
+FLAGS = ("-I", "-S", "-B", "-X", "pycache_prefix=/dev/null")
+
+
+class Mismatch(ValueError):
+    """Only fixed boundary names may appear in the public diagnostic."""
+
+
+def require(condition, boundary):
+    if not condition:
+        raise Mismatch(boundary)
+
+
+def check_isolation():
+    flags = sys.flags
+    require(
+        flags.isolated
+        and flags.no_site
+        and flags.dont_write_bytecode
+        and sys.pycache_prefix == "/dev/null"
+        and sys.version_info[:3] == (3, 13, 9),
+        "interpreter isolation",
+    )
+
+
+def verify_launcher(root):
+    python = root / "bin/python"
+    launcher = root / "bin/aitm"
+    require(
+        python.is_file()
+        and os.access(python, os.X_OK)
+        and sha256(python.read_bytes()).hexdigest() == PYTHON,
+        "interpreter",
+    )
+    require(
+        launcher.is_file()
+        and launcher.resolve() == launcher
+        and os.access(launcher, os.X_OK),
+        "launcher",
+    )
+    raw = launcher.read_bytes()
+    shebang, _, body = raw.partition(b"\n")
+    require(
+        shebang == b"#!" + os.fsencode(python) and sha256(body).hexdigest() == LAUNCHER,
+        "launcher",
+    )
+    return sha256(raw).hexdigest()
+
+
+def payload_files(directory):
+    for path in directory.iterdir():
+        require(not path.is_symlink(), "payload link")
+        if path.is_dir():
+            # check_isolation has already redirected all cache reads to /dev/null.
+            if path.name != "__pycache__":
+                yield from payload_files(path)
+        else:
+            require(path.is_file(), "payload type")
+            yield path
+
+
+def verify_packages(site, wheels):
+    require(site.is_dir() and site.resolve() == site, "payload site")
+    verified = set()
+    for name, digest in WHEELS.items():
+        wheel = wheels / name
+        require(wheel.is_file() and not wheel.is_symlink(), "wheel")
+        raw = wheel.read_bytes()
+        require(sha256(raw).hexdigest() == digest, "wheel digest")
+        package = name.split("-", 1)[0]
+        root = site / package
+        require(root.is_dir() and not root.is_symlink(), "payload root")
+        with ZipFile(io.BytesIO(raw)) as archive:
+            expected = {
+                n
+                for n in archive.namelist()
+                if n.startswith(package + "/") and not n.endswith("/")
+            }
+            actual = {p.relative_to(site).as_posix() for p in payload_files(root)}
+            require(expected and actual == expected, "payload inventory")
+            for member in sorted(expected):
+                require(
+                    (site / member).read_bytes() == archive.read(member),
+                    "payload bytes",
+                )
+        verified.update(expected)
+    return verified
+
+
+def check_origins(modules, site, verified):
+    for name, module in modules.items():
+        if name.partition(".")[0] not in ("aitm_core", "aitm_github"):
+            continue
+        stem = name.replace(".", "/")
+        allowed = {stem + ".py", stem + "/__init__.py"} & verified
+        require(
+            getattr(module, "__file__", None) in {str(site / p) for p in allowed},
+            "import origin",
+        )
+
+
+def check_ports(main):
+    signature = inspect.signature(main)
+    for name in PORTS:
+        port = signature.parameters.get(name)
+        require(
+            port
+            and port.kind in (port.KEYWORD_ONLY, port.POSITIONAL_OR_KEYWORD)
+            and port.default is None,
+            "interface " + name,
+        )
+    try:
+        signature.bind()
+    except TypeError as exc:
+        raise Mismatch("interface defaults") from exc
+
+
+def read_once(main):
+    output = io.StringIO()
+    saved = sys.argv
+    try:
+        sys.argv = [
+            "aitm",
+            "--json",
+            "migrate",
+            "v0",
+            "--dry-run",
+            "--tip",
+            TIP,
+            "--planning-branch",
+            "planning",
+            "--default-branch",
+            "trunk",
+        ]
+        with redirect_stdout(output):
+            code = main()
+    finally:
+        sys.argv = saved
+    digest = sha256(output.getvalue().encode()).hexdigest()
+    require(code == 0 and digest == RESULT, "read result")
+    return digest
+
+
+def dispatch(root, wheels, site, verified):
+    python = root / "bin/python"
+    if sys.executable != str(python):
+        # The new interpreter repeats every check before loading any application code.
+        os.execv(
+            python,
+            [
+                str(python),
+                *FLAGS,
+                str(Path(__file__).resolve()),
+                str(root),
+                str(wheels),
+                "--selected",
+            ],
+        )
+    sys.path.append(str(site))
+    imports = ("aitm_core", "aitm_github", "aitm_core.cli.app")
+    for name in imports:
+        spec = find_spec(name)
+        member = name.replace(".", "/") + (
+            ".py" if name.endswith(".app") else "/__init__.py"
+        )
+        require(
+            spec and spec.origin == str(site / member) and member in verified,
+            "import " + name,
+        )
+        import_module(name)
+    main = sys.modules["aitm_core.cli.app"].main
+    check_origins(sys.modules, site, verified)
+    check_ports(main)
+    result = read_once(main)
+    check_origins(sys.modules, site, verified)
+    return {"imports": imports, "interfaces": PORTS, "input": TIP, "result": result}
+
+
+def qualify(root, wheels):
+    check_isolation()
+    for path in (root, wheels):
+        require(
+            path.is_absolute() and path.resolve() == path and path.is_dir(), "location"
+        )
+    launcher = verify_launcher(root)
+    site = root / "lib/python3.13/site-packages"
+    verified = verify_packages(site, wheels)
+    return {
+        "build": BUILD,
+        "location": sha256(os.fsencode(root)).hexdigest(),
+        "interpreter": PYTHON,
+        "launcher": launcher,
+        "wheels": WHEELS,
+        **dispatch(root, wheels, site, verified),
+    }
+
+
+if __name__ == "__main__":
+    boundary = "unavailable input"
+    try:
+        args = sys.argv[1:]
+        require(
+            len(args) == 2
+            or (
+                len(args) == 3
+                and args[2] == "--selected"
+                and sys.executable == str(Path(args[0]) / "bin/python")
+            ),
+            "invocation",
+        )
+        receipt = qualify(Path(args[0]), Path(args[1]))
+    except Mismatch as exc:
+        boundary = str(exc)
+    except (
+        OSError,
+        RuntimeError,
+        ImportError,
+        ValueError,
+        AttributeError,
+        TypeError,
+    ) as exc:
+        boundary = type(exc).__name__
+    else:
+        print(json.dumps(receipt, sort_keys=True))
+        raise SystemExit(0)
+    print(json.dumps({"expected_build": BUILD, "mismatch": boundary}), file=sys.stderr)
+    raise SystemExit(1)
LOCAL AND HOSTED TEST RESULTS
2026-12-25 UTC. Network and file writes denied for read-only signature inspection on macOS, isolated Python -IB. No operator commands or external sends. Both have the same interpreter binary digest.
PATH resolves 0edce47af26f6db957664cc97a36cd3062af9ca2. Core 0.1.0 main() -> int. Missing draft_issuer, plan_entry_issuer and projection_reader.
Selected Core d948ddf54473c4339650adbe1e22c1791306191a tree a52f7f12bcb637fe1922be7481c127f505f31912. Core 0.1.0 main(*, draft_issuer=None, projection_reader=None, plan_entry_issuer=None) -> int. GitHub package unchanged since build 4637c7bc4. Expected pins in design.
# Installed adoption preflight · #1446

25 December 2026 UTC. The [baseline](baseline.txt) includes two Core 0.1.0 installations. The selected wheel and the unchanged GitHub wheel matched 291 and 21 source files respectively under packages/{aitm-core,aitm-github}/src at d948ddf54473c4339650adbe1e22c1791306191a. The first isolated test collection failed because the adoption_launcher module did not exist. The final focused run with the existing self-adoption tests passed 16 checks. The locked run with file checks and category tests passed 106. Use the repo and tools/ci in PYTHONPATH for that test collection. An initial run without tools/ci could not resolve file_checks. Both changed Python files pass locked Ruff format and lint. The external-call guard passes against the full base SHA with five exact new sites.

## Real replay

Install the two [pinned wheels](../design/launcher.md) into fresh private uv environments with CPython 3.13.9 and uv pip install --offline --link-mode copy. Compare contents with the independently pinned checkout. From the trusted repository use the procedure in docs/learn/private-build.md. No PATH change, global install or hosted command. Each check uses empty inherited credentials, macOS network denial and no file writes except /dev/null. The caller alone captures output. A preliminary sandbox denied even /dev/null so Git failed check-ref-format. The check refused the resulting integrity error. A network-denied diagnostic control succeeded. The definitive runs below allow only the null device for writes.

| Input | Exit | Record |
|---|---:|---|
| Existing PATH venv 0edce47af26f, supplied by absolute root | 1 | [Stale payload inventory](evidence/stale.stderr) |
| Selected private root | 0 | [First receipt](evidence/first.json) |
| Same selected root again | 0 | [Repeat receipt](evidence/repeat.json) |
| Independent disposable installation before mutation | 0 | [Control receipt](evidence/control.json) |
| Append a comment to disposable aitm_core/cli/app.py | 1 | [Payload bytes](evidence/changed.stderr) |
| Then append a comment to disposable bin/aitm | 1 | [Launcher](evidence/launcher.stderr) |

All refusals produced empty stdout. The unit spy verifies dispatch does not run for these mismatch classes. Both positive receipts are byte-identical and the first receipt still matched its original digest after negative controls. The second location has a distinct location and launcher digest. Every success verified exactly one dry run against 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 and the accepted #1445 output digest. Zero external sends and no native writes in the checks. [Checksums](evidence/SHA256SUMS). This local selection gives no hosted authority.
{"build": "d948ddf54473c4339650adbe1e22c1791306191a", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "2c83077d66829d7db9f596f5ac2b1a15011313992bcd093b7ce0c31e053aecb8", "location": "3df9db59c5de84c865f38060825650340ba9da50dc1cc9f9ad714e5290c7254e", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa"}}
{"build": "d948ddf54473c4339650adbe1e22c1791306191a", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "365f19f5724cac640748b98d647cae593f35c24fd544e88d911d9ad890fa42c8", "location": "48a58a52bbfb9e9197ff71353245dc12dc31c661fd7affc75d3e4d55d02bdc10", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa"}}
{"build": "d948ddf54473c4339650adbe1e22c1791306191a", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "365f19f5724cac640748b98d647cae593f35c24fd544e88d911d9ad890fa42c8", "location": "48a58a52bbfb9e9197ff71353245dc12dc31c661fd7affc75d3e4d55d02bdc10", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa"}}
{"expected_build": "d948ddf54473c4339650adbe1e22c1791306191a", "mismatch": "payload bytes"}
{"expected_build": "d948ddf54473c4339650adbe1e22c1791306191a", "mismatch": "launcher"}
{"expected_build": "d948ddf54473c4339650adbe1e22c1791306191a", "mismatch": "payload inventory"}
593c8f9f6e0e29537ce95b13cf5fc96cf5c624201d28eea905ba633764e967e5  changed.stderr
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  changed.stdout
fcb673c3c8d22b8163b95b2c62592bb9b41d7090ec4c45d23f50ed0a82e12134  control.json
d08b051b421794305ba4f3036f2ac91c8a4e1863a8e70f36d53d75c4219771fa  first.json
0456dde06c431d9697773226327a356ce6cc8fdd20bef736a30d16a69c8cf3f7  launcher.stderr
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  launcher.stdout
d08b051b421794305ba4f3036f2ac91c8a4e1863a8e70f36d53d75c4219771fa  repeat.json
08cf097eb3ae92b1e59f43ff5973855cf6f13577391bff602361fa33fe86c20a  stale.stderr
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  stale.stdout
{"parents":["d948ddf54473c4339650adbe1e22c1791306191a","bafdbc6ba8ed47f92ef1a46f72b8104d84091716"],"sha":"a93bda27818709bad90ad76549991c340d9bb234","tree":"63ffc30ad6da7a2a755ce7c7ac3978b68683c93e"}
[{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159916131045","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159912692267","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159912571189","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159912333058","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159912296555","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159912299393","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159912299352","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911579916","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911579914","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911580012","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911579926","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911579905","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911579883","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400870/job/159911563843","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911510591","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400957/job/159911441814","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400776/job/159911441416","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400812/job/159911441579","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51728401010/job/159911442114","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400870/job/159911442631","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159911441373","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159911442311","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159911441988","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911442642","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159911441895","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400922/job/159911442938","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159911442386","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400806/job/159911441407","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159911441693","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400854/job/159911441834","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400778/job/159911442321","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400845/job/159911441380","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400957/job/159911444634","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51728400957/job/159911443729","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
END PR #1451
