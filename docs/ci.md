# Repository CI

Ordinary same-repository PRs use GitHub's tested merge and the stable `aitm-ci` job. The trusted base selector compares both exact Git trees and records a disposition for every changed path. Qualified source and fixture changes run the declared consumer modules. Shared inputs, unclassified paths, moves, removals and changed consumer inventories require the full applicable suite. Explicit no-impact documentation rules still run the helper checks and wheel smoke.

A narrowed PR runs the full suite on its first successful attempt for the exact PR, base, selector, policy and selected modules. The signed gate publishes a stamp only after the full run and all required checks pass. A later push with that same identity still runs the mapped check and can reuse the stamp from a completed successful run. Superseded runs are cancelled. The full product and CLI suite uses three pytest-xdist workers on Ubuntu 24.04 runners and may take up to 20 minutes. The initial bootstrap observer uses the serial path. Trunk pushes verify their own tree.

The path map qualifies a small set of inputs. Its declarations describe how each input reaches the tests and bind the audited package and CI consumer inventory. If that inventory changes, a later change to the input runs full until the mapping is reviewed again. The trusted verifier compares the signed selection with the two Git trees and checks that each selected module has a passing call.

The collector and CI helpers each have an unrounded 90% line floor. Coverage includes unimported production code, records branch coverage separately, and measures normally exiting CLI and service child processes before combining raw shards. Tests added for coverage must verify a behavior, an invariant or a failure/recovery outcome.

Use the locked toolchain from the repository root.

```sh
uv sync --project packages/aitm-usage --locked --python 3.13.9
(cd packages/aitm-usage && .venv/bin/ruff check . && .venv/bin/ruff format --check .)
packages/aitm-usage/.venv/bin/ruff check --config packages/aitm-usage/pyproject.toml tools/ci
packages/aitm-usage/.venv/bin/ruff format --check --config packages/aitm-usage/pyproject.toml tools/ci
go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12
```

To verify a hosted PR run, read the authenticated PR, workflow, latest attempt and jobs. Verify the attempt archive and signed subject against the ordinary PR merge ref. Compare the signed source and invocation with the live base and head, workflow and policy controls, and both raw line floors. The signed artifact contains sanitized evidence and creates a public GitHub attestation and Sigstore transparency record.

The isolated Ubuntu base lane uses the delivered observer and policy from the exact target. It uses a private scratch directory under the sticky system temporary directory for custody fixtures and their pinned interpreter. The [hosted base qualification](https://github.com/kburson/aitm/actions/runs/43726916730) compares serial and parallel outcomes from the same source and runner image. On initial bootstrap it uses the independently reviewed and digest-pinned standalone blobs. The signer downloads only the exact collector archive, verifies the raw digest and allowed member, and signs the fixed evidence file without candidate checkout or executable input. The runner fetches the independently landed Actions custody program and transport without credentials and verifies both SHA-256 pins. Credentialed reads execute the checked program in isolated system Python. The pinned artifact download and attestation actions retain their existing permissions and validation rules.

## Platform lanes

Ubuntu runs the signed PR gate and the shared installed-wheel effort suite.
The isolated macOS and Windows sweep covers native platform behavior.
The same sweep supports manual platform and release qualification.
See [AITM Usage platform requirements](platform-requirements.md) for the user
requirements behind these checks and the supported package boundaries.

## Integration and per-file coverage checks

Pull requests targeting trunk run **Integration cap and #1045 coverage floor**
against GitHub's tested merge tree on Linux. The PR counts each collected
node ID once across the category catalog, Core, Core developer tooling and
boundary cases. It charges Darwin-only catalog integration cases to both
counts and gives no credit for unverified Darwin-only units. Core, tooling
and boundary cases must collect on Linux even when execution requires a
native host. Use runtime skips for those cases.

At 07:11 UTC daily, **Publish code coverage** repeats the thresholds with
the actual union of Linux and Darwin collections on trunk. Manual dispatch
also checks both hosts. Only successful CI push runs feed Pages publication.
Update the
[category catalog](../tools/ci/category_sweep_catalog.tsv) and
[Core tooling classifications](../tools/ci/core_tooling_categories.tsv) when
their test inventories change. The check fails above 8% integration, using the
integer counts before rounding.

The check runs the full Linux coverage suites for Core, Usage, and tooling.
Every applicable line and branch metric for the
[162 files from #1045](../tools/ci/coverage_1045_targets.csv) must exceed 90%.
Missing coverage fails the check. A metric with zero eligible lines or branches
is inapplicable. Coverage publication continues from successful trunk CI.

## Installed Core validation

Core CI calls **Core installed wheel** with the ten-minute Linux PR profile.
It checks wheel identity, containment, CLI command availability and smoke tests.
At 07:17 UTC daily and on manual dispatch the full profile also checks
transition and performance budgets, guarded contracts and installed native
integration on Linux and macOS. Full qualification compares the artifact and
harness across both hosts. Release qualification requires full evidence.

For either independent check, link the run, attempt and tested trunk SHA.
Triage a confirmed failure and track repair separately from a runner delay.
The filesystem and Windows receipt selectors below cover a different sweep.

## Browse Linux code coverage

Open the [AITM coverage report](https://kburson.github.io/aitm/) and use
the file search or jump to Core, Usage, or Tooling. Each measured file
shows covered and total lines and branches separately. Open the file
to see annotated source and the destinations of missed branches. A
file can have no branch denominator, zero measured hits, or no
measurement. The report labels these cases separately.

The commit and CI links at the top identify the exact Linux run. Core
coverage represents the unit tests. Usage coverage comes from the
full Linux trunk CI suite. Tooling combines measurements from the CI, board,
dashboard, and Core developer-tooling test suites. Files outside those measurements,
including unused tooling paths, are identified in the report. The
deferred macOS and Windows checks keep their separate receipts.

After a successful complete CI run on trunk, [Publish code coverage](https://github.com/kburson/aitm/actions/workflows/coverage-pages.yml)
builds the report and publishes it to Pages. Download the
`coverage-site-<commit>-a<attempt>` artifact from that publication run
to browse the matching HTML offline or inspect `coverage.json`. The
Pages environment restricts deployment to trunk.

When a publication fails, open its run and inspect the failed job. The
last successful site remains available. Use **Re-run all jobs** on the
publication workflow when the source artifact is available. If the
upstream CI attempt lacks a complete artifact, use **Re-run all jobs**
on that trunk CI run. Complete retries keep the measurements and
artifacts together by attempt. A superseded commit remains available
through its report artifact while the deployment job skips it.

## Verify a pull request from the target

Run the delivered verifier from a clean checkout of the current declared target with GitHub CLI 2.97.0.

```sh
python -E -s tools/ci/verify_pr.py --repo kburson/aitm --pr 123 --target trunk --output /tmp/aitm-ci-readback.json
```

The verifier reads GitHub and writes the local result. For a reviewed gate-control change, pass `--reviewed-tree <tested-tree-sha>` from the existing source review. A stale run, incomplete attempt, invalid bundle or mismatched merge holds the result. The verifier does not change branch protection or merge the PR.

The signed Linux receipt records the requested runner label and observed image
build for each Python job. Both requests must match the same versioned Ubuntu
label, both images must match that Ubuntu release, and both interpreters must
match the pinned runtime. Different image builds of that release can pass.
The verifier checks each request against the authenticated Actions job labels.

## Check maintained files locally

Use Node 24.22.2 and the locked lint environments from the repository root.

```sh
npm ci --prefix tools/ci/file-lint --ignore-scripts --no-audit --no-fund
uv sync --project tools/ci/file-lint --locked --python 3.13.9
uv run --project packages/aitm-usage --locked --no-dev --python 3.13.9 \
  python tools/ci/file_checks.py --root . \
    --markdownlint tools/ci/file-lint/node_modules/.bin/markdownlint-cli2 \
    --yamllint tools/ci/file-lint/.venv/bin/yamllint
```

The file lane checks tracked Markdown and YAML with markdownlint-cli2 and yamllint. Markdown runs against a clean copy of the tracked inputs with the selected configuration. The file lane flags YAML's file-wide lint suppression. It parses tracked JSON strictly and checks the declared CI policy, rate card and activation receipt formats. The existing quality job also runs actionlint for Actions workflow semantics. JSON Lines and compressed evidence use separate formats.

The required file-checks job runs ESLint with typescript-eslint, `tsc --noEmit`, and Vitest with an unrounded 90% V8 line floor for the viewer. TypeScript inputs outside its manifest, compiler configuration and direct src/*.ts modules remain held pending a required lane.

The separate Private viewer workflow rebuilds private #72 on an ephemeral runner. Both the wheel and the runtime dependency export must match their SHA-256 pins. After verifying the installed package, it adds pytest 9.2.0 as test tooling with runtime constraints. This extra test harness is resolved separately from the hashed runtime. It runs a synthetic preview and Chrome checks. No viewer snapshots or packages are uploaded. See the [local procedure](../packages/aitm-viewer/README.md).

The native macOS ACL and FSEvents checks can be run on demand from the package directory.

```sh
cd packages/aitm-usage
uv run --locked pytest tests/test_host_watch.py native-tests
```

The Python jobs retain the full applicable test inventory, slow test durations, setup and run timings, and the cold or warm cache result. Use those observations when evaluating test scheduling as the suite grows.

## Report pinned obligations for an uncommitted change

Run the report from a trusted checkout containing the tooling. Pass the inspected
checkout separately and use its exact 40-character HEAD commit for `--base`.
Use `-B` to keep Python from writing bytecode caches in the tooling checkout.

```sh
python -B -E -s -m tools.ci.tia.working_tree_report \
  --repo /path/to/inspected/checkout \
  --base 8799c5a445dd4b51d499132e9a314b64796ae918
```

Version 1 supports an edit confined to appending LF-terminated ASCII comments
and blank lines to the audited Grok scope hook source, with the original bytes
and file mode preserved. It admits the evidence anchor shown above and the
post-supervisor anchor at `4ae28dba1493c2171bd8097e58195198c4001a51`, plus
their reviewed tooling delivery shapes, including the portable launcher. Other committed changes require fresh
qualification. Use separate
checkouts if the inspected checkout contains edits to the tooling. Git-ignored
files are outside the effective snapshot.

A positive JSON report exits 0 with `mode: pinned-mapped-obligations`, the observed
snapshot, the admission evidence, and the pinned test IDs. The original anchor
assigns 30 tests. The post-supervisor inventory assigns 38 on Linux and 36 on
Darwin, and reports the platform and any excluded Linux-only IDs. The candidate
inventory and impact completeness are both `unqualified`. The command reads
captured data without importing candidate Python or running tests.

An unavailable report exits 2 with a machine-readable `reason` and an empty
`node_ids` array. This includes invalid arguments, an unsupported or clean
worktree, and an observation that changed during the report. Bind any subsequent
action to the reported snapshot and revalidate it before use.

## Run pinned obligations before committing

On Linux or macOS with `uv`, CPython 3.13.9, and Git supporting
`--no-lazy-fetch` on PATH, run this command from the trusted tooling checkout. Use the exact HEAD of the inspected checkout.

```sh
python -B -E -s -m tools.ci.tia.working_tree_run \
  --repo /path/to/inspected/checkout \
  --base "$(git -C /path/to/inspected/checkout rev-parse HEAD)"
```

The command uses the report above as its assignment. It runs only those node
IDs in a separate pytest process on a private copy of the effective snapshot.
It rechecks the report before and after execution. JSON on stdout includes the
assignment, an invocation ID, the OS process return code and the matched
pytest receipt. Exit 0 means all assigned tests passed with complete phase
evidence. Exit 1 means the worker exited 1 with a complete matching failure
receipt. Exit 2 means unavailable, including an unsupported change, drift,
or incomplete or inconsistent evidence.

The result is labeled `local_advisory`. Test phase evidence comes from a pytest
plugin inside the same-account worker. Use this manual command for cooperative
local feedback. The original report's candidate inventory and impact
completeness fields remain unqualified.

## Probe affected tests for exact Git inputs

Run the advisory probe from the tooling checkout with CPython 3.13.9, uv,
and Git supporting `--no-lazy-fetch`. The inspected checkout is explicit.

```sh
python -B -E -s -m tools.ci.tia.probe \
  --repo /path/to/checkout --parent "$parent_commit" --input index
```

Use the full commit ID of the chosen branch parent in a checkout with full
Git history. The probe resolves one merge base of that commit and HEAD.
`index` reads staged blob contents and modes, even if the same file has an unstaged edit. Use `head` to read the
committed HEAD tree independently of staged, unstaged, and untracked changes.

For `--input pr`, pass the literal PR base as `--parent`, plus the full
`--pr-head`, `--tested-commit`, and `--tested-tree`. The tested commit
must have exactly the base and head as its ordered parents. The probe records
the PR divergence point separately and compares the literal base to the
tested merge tree. This checks Git object identity. Hosted authentication is
a separate check.

The JSON plan binds the input, observed inventories, selected pytest IDs,
witnesses, and uncertainty. Run it on cooperative checkouts. It collects
pytest inventory in private copies and leaves the inspected Git inputs alone.
A full decision lists the full applicable candidate inventory. Missing or
changed inputs or an unavailable candidate inventory return exit 2 with no
assignment. An emitted plan returns exit 0. The production PR gate continues
to use the hosted path map.

## Local category sweep

Run the opt-in full sweep from a clean AITM checkout with Python 3.13, uv,
Git, and the native tools used by the suite. The checkout needs complete
Git history, including the historical planning fixture
`17761cc1928fd916cf32a9c078d4a742bfcb32b8`. Use a new output directory outside
the checkout.

```sh
python3.13 -m tools.ci.category_sweep run --output /tmp/aitm-sweep
```

The command collects five profiles, reconciles the exact IDs to the reviewed
Darwin or Linux catalog, and runs the nonempty categories concurrently. The
catalog includes the known platform differences and leaves an empty category
visible in the plan. A changed inventory requires a reviewed catalog update
before the full sweep can pass.

Each category gets a standalone checkout, locked environment, private temporary
state and separate output. Linux keeps the workspace, custody fixtures and
managed Python under a private directory in `/var/tmp`. The coordinator checks
every phase and both required child results before writing `result.json`. If a
run fails, inspect its category and profile logs. Rerun into a new directory. Add
`--serial` for the unsharded reference on the same committed source.

The ordinary affected-test command and the hosted PR path-map check remain the
usual entry points for validating a change.

## Hosted category sweep

**Category full sweep** runs daily at 23:23 UTC on `trunk`. You can also dispatch
it manually on `trunk`. The two triggers share one concurrency group. An
active run finishes, and GitHub can replace the one pending run with a newer
request. To disable the daily trigger, remove the `schedule` block through a
PR and keep `workflow_dispatch`.

The workflow publishes one Ubuntu job per nonempty category, then
verifies the exact Linux assignment. Each job collects the full Linux
inventory to detect drift before running its assigned slices. Workers
retain the same pinned historical planning fixture used by the local
sweep. The separate native platform sweep owns Darwin execution.

The reconcile job requires every planned receipt for its source and workflow
attempt. A passing run uploads `category-verdict.json`, including the empty
categories and per-job timings. A failed or incomplete worker prevents a passing
verdict. Re-run all jobs for a fresh attempt.

Use Actions job timestamps for queue delays and workflow bootstrap. Each shard
receipt separates collection and environment setup from test execution and
receipt sealing. Failed test output is available in the shard's Actions log.

Check the scheduled event history against the expected UTC slot.

```sh
gh run list --workflow category-full-sweep.yml --event schedule --branch trunk \
  --json databaseId,createdAt,startedAt,headSha,status,conclusion,url
```

GitHub may register a scheduled event after the expected slot. Compare the
slot with the run's registration and start timestamps. Record an absent slot
when there is no corresponding scheduled run and note any later arrival. For a
registered run, use its run ID and attempt to find the expected worker
artifacts and `category-verdict-a<attempt>`. A failed, cancelled or incomplete
attempt has no passing verdict. A manual run has its own event and receipts.

### Native platform sweep

The native workflow runs on trunk daily at 23:41 UTC. Manual recovery
dispatches that workflow on trunk and uses the same concurrency group.
The workflow refuses other refs before requesting native runners.
Both jobs verify their checkout against the Actions source SHA and
include that SHA and the attempt in artifact names. The macOS job
publishes its filesystem pytest report. The Windows job publishes its
wheel and NTFS reports and calibrated Git observation when available.
The macOS job retains the existing macOS 15 filesystem runtime. It
covers the native directory and Darwin-specific rename test variants
previously assigned to the category sweep. To run only the Darwin
Git process diagnostic, select its option when dispatching the same
workflow on trunk.

Native runner allocation and results are independent of required
Linux CI and the scheduled category verdict. Use the sweep run URL,
tested trunk SHA, and attempt when attaching deferred native evidence.

For C04 Git process qualification, manually dispatch the native
workflow on trunk with the C04 qualification option. The run uses one
macOS observer job for G02, G03 private fetch, G06, and R02, and one
Windows job that runs installed NTFS once under the calibrated observer.
Ordinary schedules
use the existing native checks. Match the qualification run's exact
source to the Linux roster and zero-workflow receipts. Require every
named witness below ten starts, zero workflow starts, and at most 100
starts across the required lanes.

### Deferred native requests and delivery admission

From the source checkout, use the native validation command with a current
planning checkout. At story closure, put the request fields in a JSON file and
run the registration command. Commit the returned receipt on planning and link
it from the delivery PR and the story.

```sh
python3 -m tools.ci.native_validation --planning ../planning register request.json
python3 -m tools.ci.native_validation --planning ../planning reconcile STORY REQUEST RUN ATTEMPT
python3 -m tools.ci.native_validation --planning ../planning status
python3 -m tools.ci.native_validation --planning ../planning admit ordinary
```

The request JSON contains `id`, `story`, `pr`, `landed` (the full trunk SHA),
`registered_at` and `slot` (UTC timestamps), `owner` (triage and repair contact),
and `checks` (an array of affected selector IDs). The selector IDs are
`darwin-filesystem`, `windows-wheel`, `windows-ntfs`, and `windows-observer`.
On retry, use the original request ID, schedule and registration time.

Triage each new attempt in the isolated sweep against the affected receipts.
The reconciler authenticates the run and attempt with the GitHub CLI, checks its
trunk ancestry and recorded job and test evidence, and writes an observation
beside the receipt. Commit observations on planning so the next maintainer
can see them. The receipt stays pending for skipped or unverified checks.
Review pending infrastructure failures and requests that are still pending 24
hours after their scheduled slot. Recover through the same sweep.

Use the admission check immediately before starting or accepting ordinary
story work, after pulling current planning. Admission reads completed sweep
attempts through the authenticated CLI and adds new observations. Publish
them on planning before starting or accepting the story. Exit 1 means an
active verified failure holds ordinary work. Exit 2 means the admission
command could not authenticate the required history or selector definition.
Resolve that evidence problem and rerun admission. A later authenticated
result for the same selector can resolve a recorded definition mismatch.
Queued, skipped and
infrastructure-only native checks preserve the previous hold decision. Repair and revalidation use their
corresponding admission purposes. After the repair lands on trunk, reconcile a
passing sweep with `--repair REPAIR_TRUNK_SHA`. Clearing evidence identifies
the original failure and includes the previously failing tests. Reopen a
completed story only when the evidence attributes the failure to its delivery.

### Deferred sweep notifications and repair

The [monitor](https://github.com/kburson/aitm/actions/workflows/deferred-sweeps.yml)
checks trunk after sweep completion, after push CI, on manual dispatch and at
minute 27 each hour. It updates one GitHub Actions comment on [#418](https://github.com/kburson/aitm/issues/418).
The separate category advisory in the issue body keeps its original format
and decision rules. Neither the monitor nor its alerts are required checks.

The monitor looks back seven days. It checks category, routine native,
inventory and installed-wheel qualification daily. It also monitors manual
Darwin diagnostics, Git qualification, fast story shadow and full suite
shadow when used. It excludes PR runs, Pages publication and releases.
The independent comparisons require both hosts and the comparison job.
The comment links to attempts and shows the last observed platform passes.

- Runner acquisition failures allow up to two automatic reruns of the
  original run. Intentional whole-run cancellation stops retries. A missed
  daily pass for 24 hours raises an infrastructure issue assigned to kburson,
  including when no run started. A later complete pass clears the alert.
- A failed validation step with test failure or threshold evidence opens a
  P1 bug assigned to kburson. Ambiguous failures get an investigation issue.
  Each scope keeps one open issue per type. Review the linked job evidence.
- After verifying attribution, kburson can comment `/attribute #123 via #456`
  on the defect. The monitor checks that completed story 123 links merged
  PR 456 and that the failing source includes its merge before reopening it.
- Include a standalone `Repairs #789` line in the repair PR body, replacing
  789 with the defect number. Use this wording to avoid premature automatic
  closure. A fast shadow also needs an `Admission SHA` line with its reviewed
  40-character planning revision. The monitor requests the affected sweep
  when the repair lands. Only a verified pass containing the repair closes
  the defect. Reopened stories retain their own delivery review.
- If a monitor run fails, check its Actions log and dispatch it again from
  trunk. Use `python3 -m tools.ci.sweep_monitor` for a read-only preview.
  Writes run only in the trunk monitor. The native receipt commands above
  continue to govern their existing selectors and verified failure holds.

### Scheduled sweep advisory

[The advisory issue](https://github.com/kburson/aitm/issues/418) shows the
last verified scheduled result and its exact original attempt. A failure or
timeout sets the flag. Only a later scheduled run with verified reconciliation
clears it. A rerun, cancelled run, manual sweep or missing slot does not alter
the decision. The timestamp is GitHub's last update time for the accepted
original attempt. It is not a heartbeat.

From the repository checkout, use the GitHub CLI's authenticated session
with read access to the issue, runs, checks and repository contents.

```sh
python tools/ci/scheduled_sweep_flag.py check
python tools/ci/scheduled_sweep_flag.py check --json
```

Both commands read #418 and check its linked attempt directly against
GitHub Actions. A clear result also requires verification of the
attempt's reconcile job and source. The commands return 0 for a verified
active or clear flag and 2 when unavailable. JSON includes the advisory
record and `run_url` for an active or clear result. Unavailable output
has `run: null` and a `reason` such as `uninitialized`,
`store-unavailable`, `invalid-record`, `evidence-unavailable`, or
`evidence-mismatch`.

The result is as of the linked attempt's UTC timestamp. A delayed
publisher or newly scheduled attempt can make the issue's link older
than the latest Actions history. Use the workflow's run history to
investigate gaps.

Completion and manual requests use the same serialized publisher. After a
missed update or a failed publisher job, reconcile from authenticated Actions
history on `trunk`.

```sh
gh workflow run scheduled-sweep-flag.yml --ref trunk
gh run list --workflow scheduled-sweep-flag.yml --branch trunk --limit 5
```

The publisher uses its built-in Actions token and updates only the body of
the issue pinned in `tools/ci/scheduled_sweep_flag.json`. The issue is an
editable advisory cache. Open its linked sweep attempt and verify the
source and conclusion in GitHub Actions before acting on the flag.
Reconciliation derives the result from authenticated Actions history. An
unverified newer result or unavailable history leaves the body as it was.

Use the issue's edit history to inspect changes to #418. A valid manual
edit cannot set the run ordering used by reconciliation. A newer cached
link missing from the run list is checked directly against Actions. A
dead or unrelated link cannot suppress a verified result. If the body is
malformed, use its edit history to recover the last generated advisory and
verify the linked result before reconciling again. For backlog item changes
and timing, see the `planning` branch history.

For a closed
issue, verify its identity and body before restoring access. For a corrupt or
missing record, stop the publisher and retain the issue edit history. Recover
through a reviewed replacement binding. Set its `activation_floor` at or
above the last verified run number. If that number cannot be established, require a verified
scheduled run registered after the publisher was paused before initializing
the replacement. Run the same reconciliation after restoring the binding.

## Core workspace filesystem

Core binds confined worktree reads, directory scans, and file publication to
the selected `WorkspaceFilesystem`. The native implementation requires macOS
or Linux and descriptor-relative filesystem operations. The Core integration
suite exercises symlink refusal, destination preservation, and exact bytes
on a real filesystem.

Create-only publication never overwrites an existing destination. Replacement
checks the observed bytes before an atomic rename. POSIX does not combine that
check and rename into a compare-and-swap against unrelated writers.

## External call guard

File checks scan tracked production Python, repository shell scripts and
Makefile recipes, and GitHub Actions run blocks, including the planning
relay template. The guard recognizes direct Git and GitHub CLI launches,
common Python HTTP client calls, raw Git wrappers, and inline GitHub
Script API calls. It also detects recognizable Python native file operations,
process launches, and SQLite connection calls. A Python finding is bound to its file, scope, family,
and normalized call. A workflow finding is bound to its path, job, step,
family, and logical line. The check counts repeated identical calls.

The checked-in policy lists adapter permissions and exact runner
operations. Candidate policy files containing a legacy allowlist are
rejected. The guard can read historical policies on an exact trusted base
during a transition. Each call in the tested merge must belong to an
approved adapter boundary or match an exact runner operation. Native
operations may share an invocation with a Git or HTTP finding. Changes
to the policy or check are CI control changes and require exact-tree review.

This is a static regression check. Dynamic execution and receiver
resolution remain review obligations. The operation inventory describes
which external behavior each adapter must qualify.

## GitHub read transport

### GitHub REST qualification

The qualification command defaults to read-only and runs outside PR CI.
Use a pre-provisioned private fixture approved by its owner. The command
requires the manifest digest, verifies the repository name and database
ID, and excludes AITM's production repository by both identifiers.

The `aitm.github-rest-fixtures/v1` manifest binds the following values.

- `repository`, `repository_id`, and `gh_sha256`
- `workflow_id`, `run_id`, `attempt`, `head_sha`, and the two `job_ids`
  of an existing run attempt
- `artifact_id` and `archive_sha256` for that run's bounded ZIP
- `issue_number`, `issue_id`, and `issue_body_sha256` for an existing
  open advisory issue, plus a distinct approved `missing_issue_number`

Supply the approved API credential through `AITM_REST_QUALIFICATION_TOKEN`.
The command uses that explicit value for every provider call. An operator
can supply the existing owner's GitHub CLI credential in the process
environment.

```sh
python tools/ci/github_rest_qualification.py \
  --scope "$APPROVED_SCOPE" --scope-sha256 "$APPROVED_SCOPE_SHA256" \
  --gh "$APPROVED_ABSOLUTE_GH"
```

A successful read-only run reports `read_status: passed` and exits 2.
For complete qualification, use the `aitm.github-rest-fixtures/v2`
manifest with all the same fields and `exclusive_fixture: true`, and
pass `--apply`. The owner must reserve the disposable repository for
this run with no concurrent writers. The command checks that the sole
collaborator is the owner, that the credential has administrative access
to the fixture, and that no repository webhooks are configured.

GitHub issue PATCH lacks a documented conditional-write contract. In the
exclusive fixture, the command changes only the advisory body and
independently verifies the change and exact restoration. Unexpected
readback or an uncertain acknowledgement stops advisory writes and
records unverified cleanup for operator inspection. The command then
temporarily archives the fixture, verifies an authenticated HTTP 403 for
an issue PATCH with the original body, and verifies the repository and
issue after unarchiving. That witness covers repository policy denial.
[GitHub REST request guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests)

A complete run exits 0 and reports `status: qualified` only after both
checks and cleanup succeed. Retain the receipt with the exact revision.
The receipt omits credentials, response bodies, and archive contents.

### Transport behavior

Repository tooling can construct `GhTransport` with an absolute `gh`
executable, an owner/repository, an explicit token, and request limits.
REST reads preserve response bytes. REST pagination follows continuation
links on the same GitHub API host and repository resource within one deadline,
page limit, and byte limit. Supply `repository_id` from trusted configuration
when GitHub returns numeric repository links. It must identify the configured
owner/repository. Requests continue through the original owner/repository path.
GraphQL sends query variables in a JSON body and
refuses partial responses. Transport failures carry a typed kind and
optional HTTP status.

The selected transport uses POSIX subprocess pipes. Credentialless CI
uses fixture responses or a local Python child and exercises the same
CLI entry points. The live trunk advisory and incident intake share the
typed REST client for protected-branch readback, Actions run attempts,
jobs, checks, and bounded archive reads. Their policy checks bind the
archive and its source to the exact branch and attempt. The PR verifier
retains its pinned CLI invocation for attestation verification.

Authenticated REST and GraphQL qualification used the existing account
against the approved disposable repository. The sanitized receipts cover
readback and restoration with the selected GitHub CLI. Every later live
or scheduled run requires approval for its own target and operations.
See the [external runtime qualification matrix](platform-requirements.md#external-runtime-qualification)
for host results, exact operation scope, and fixture-only capabilities.

## Core Git host providers

Installed extensions or injected Core ports supply Git host behavior. Core's
provider tests cover declared selection, lazy factories, exact branch-protection
requests, and managed capability qualification with local fakes. The installed
extension fixture covers discovery and registration. Authenticated behavior of
external extensions requires separate provider-specific evidence.

For recognized direct `gh` and HTTP calls in Core, file checks accept ownership
only at an exact symbol inside a provider adapter. The fake-backed workflow
tests audit Python network events and child launches on the exercised paths.

## Calibrate Linux Git process observation

The Core Linux containment job runs its existing native tests unobserved,
then calibrates a separate observer with the unchanged Bubblewrap capability
probe. The calibration uses unprivileged, parent-launched strace. It follows
process creation through the last traced exit and sees absolute Git execs
even when a child discards its environment. A missing executable, a
non-Git child and a Git child that outlives pytest are included in the
calibration. The traced Bubblewrap probe runs its usual Python child. Git
starts in this calibration use the host executable outside Bubblewrap.

On an exact clean Linux checkout with strace 6.6 or newer and the Core
environment:

```sh
python -m tools.ci.linux_git_observer \
  --git /usr/bin/git --source "$CANDIDATE_COMMIT" \
  --witness linux-observer-calibration --calibrate --require-native \
  --output /tmp/git-observer-calibration.json
```

The normalized `aitm.linux-git-processes/v1` receipt binds the checkout
commit and tree, host, selected Git executable digest and version, and
checkout object format. Start records contain the binary digest, phase,
Git ancestry and process exit. Test node names are represented by their
SHA-256 digest. Raw argv, environment and traces are discarded.

For an explicitly scoped serial run, supply a stable witness identifier
and pytest arguments after `--` in place of `--calibrate`. Add the absolute
paths of its reviewed non-Git executables with `--non-git`. The observer
refuses unknown images, incomplete or unattributed process trees,
ambiguous phase boundaries and disagreement with pytest's exit. Use
trusted operating-system binary paths whose executable identity is consistent
across the observed process tree. Each lane that mounts a different Git
executable needs its own binary qualification. The observer allows up to 120
seconds to drain by default. On timeout, the tracer and its tracees are killed
and the receipt is unqualified. A refusal or an unavailable native probe also
leaves the requested run unqualified.

The same hosted Linux job publishes a separate `core-linux-git-file-transport`
receipt for the four unchanged Core remote observation, private fetch, and
leased-push witnesses. The observer selects the Git runtime before launching
pytest. With `--file-transport-helpers`, it binds exact helper names in the
selected runtime's Git exec directory to the selected image's SHA-256. A
different helper image needs a reviewed path and digest via
`--pin-git-helper PATH SHA256`. An explicit `--git-helper PATH` must share
the selected image's device and inode. Git starts retain their observed
executable path, fixture phase, and descendant attribution. The observer rechecks named paths, device/inode and digest
after the trace drains. Unknown images and changed or conflicting
identities keep the receipt unqualified. The receipt records actual counts
without applying a budget.
For signed helper suites that need them, explicitly request checkout import
roots with `--import-root . --import-root tools/ci`.
