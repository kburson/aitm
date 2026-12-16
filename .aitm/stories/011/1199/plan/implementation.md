# Reliable delivery metrics and agent accounting (#1199) Implementation Plan

> **For agentic workers** use superpowers:executing-plans or superpowers:subagent-driven-development when delegated. Track the steps below and preserve the story gates.

**Goal** — Reconcile one customer delivery clock and additive worker effort per scope, with independently qualified usage and money. Demonstrate that the same six hours of work can take six hours or one.

**Architecture** — Capture immutable facts in an opt-in local journal. Core reduces trusted inputs into a versioned report beside existing Close records. Optional readers use the same sealed report. An independent observer verifies reporting on real deliveries.

**Tech stack** — Python 3.13, existing Core canonical JSON and validation dependencies, SQLite, Decimal, pytest, existing viewer TypeScript and Vitest.

**Spec** — [Delivery time and team effort](../design/metrics.md). [Story ownership and estimates](../story.md). Baseline trunk 0b66a462ae215f620148d3623d87ef32c203718f. Recheck the interfaces at pickup.

## Global constraints

- Keep the current dependency graph. Integrate #1200 first, then fan out #1201 and #1202. Start #1203 after #1202. Run #1204 and #1206 after #1203 and #1205 after both #1201 and #1203. Join all three at #1207. Separate #1208, #1209 and #1211 after #1207. #1210 needs #1208 and #1209. Epic reconciliation needs both #1210 and #1211.
- At each pickup verify live blockers, parent phase, strategy, estimate basis and scope. Use a separate worktree per concurrent owner. Assign a single integration owner for shared paths. Re-estimate the preliminary 43.5 agent-hours at refinement. Split oversized work before dispatch. Record real assignments, shared review and integration once even during bootstrap. Mark unavailable measurements partial.
- Keep v1 reducers, schema fingerprints, pinned versions and old reader paths intact. Develop and qualify in private source checkouts pinned by commit and dependency lock or recorded environment digest. Do not distribute replacement 0.1.0 artifacts. Exchange validated bytes across package boundaries. Capability-detect v2 and hold unsupported consumers. No Core import of an extension, new runtime dependency, forced host enrollment, live rollout, historic rewrite or estimator activation.
- In paths below C, U, A, G, V and H mean packages/aitm-{core,usage,agent-cost,github,viewer,history}/src/aitm_{core,usage,agent_cost,github,viewer,history} respectively. M means C/metrics. New files unless described as edits. Keep package initializers empty. Put tests under the corresponding package tests directory, with unit/ for Core. Use local fakes for clocks, stores, transports, identities and providers. No network, real Git, subprocess or live provider in unit tests.

### Per-task test and delivery procedure

From the repository root use the prepared private Python environment with the package's declared dependencies. For each test named below set the package suffix and test path as in this first example. Run each package independently.

```sh
pkg=core
casefile=unit/test_metrics_contract.py
export PYTHONPATH="$PWD/packages/aitm-$pkg/src:$PWD/packages/aitm-core/src:$PWD/packages/aitm-usage/src"
python -m pytest -q "packages/aitm-$pkg/tests/$casefile"
```

1. Write failing examples first. Confirm missing behavior on the focused command, fixing setup failures separately. The assertions below describe observable results for test fixtures.
2. Implement one step, rerun that command to green, then run adjacent regressions and the affected package's standard checks. Run the Core suite in isolation without optional packages too. Keep both unit coverage floors at 92% or higher. Limit integration tests to external API exposure and at most 8% of automation. Record counts and any tighter repository gates separately.
3. Review the diff, stage only task paths and commit using the task heading with issue ID. Record test commands, evidence pins, gaps, independent review and delivery PR per story. Validate the combined revision through normal CI and delivery gates before releasing dependents. A checked planning step conveys no delivery authority.

## #1200 — Freeze the contract

- [ ] In unit/test_metrics_contract.py assert a complete zero round trips, a missing end cannot yield zero, a partial with a verified value fails, and a v1 additive duration stays v1. Reject unknown fields, invalid units, duplicate parents, cycles, naive times and untrusted pins.
- [ ] Add M/contract.py, M/ports.py and M/codec.py. Define frozen Scope, PlanRevision, Assignment, Fact, Checkpoint, Contribution, Quantity, Measure, Report and Decision records for spec A–F. Use distinct unit and basis enums, coverage, reasons, observed subtotal, verified value and cutoff per measure. Bind quantities and prices as decimal strings where canonical JSON numbers would lose precision. Document supported ranges and reject overflow. Include direct, shared, descendant and inclusive views.
- [ ] Define Authority, Journal, Observer, Sender and ReportStore protocols. Define decode(raw, trusted_pin) returning validated Report or typed rejection. Hash canonical bytes excluding the digest itself. Validate against externally supplied project, scope, version and digest. Add positive and negative golden bytes under tests/fixtures/metrics/ with independent arithmetic for spec F. Update tools/story_dashboard/delivery-contract.md to describe version selection and prohibit v1 fallback as v2. Prove legacy decoding unchanged.

## #1201 — Reduce clocks and effort

- [ ] In unit/test_metrics_reduce.py assert (actual_ms, effort_ms) equals (10800000,21600000) for three waves and (3600000,23400000) with six workers and the half-hour coordinator. Test root work before and after children, same actor across nested scopes, duplicate IDs, absent actors, exact zero, simultaneous grants, parking conflict, reopen and partial clocks.
- [ ] Add M/intervals.py and M/reduce.py. Implement union(spans) by sorting half-open endpoints and extending the current end with max. Implement difference using two cursors. Validate ordered cycles, tree revisions, contribution identity and causal boundaries before clipping. Return reduce_scope(scope, facts, contributions) as independent measures and labelled interval sets. Keep the gross span, closed gaps, approvals, occupancy, waits, engagement and residuals.
- [ ] Compute parked and user-only unions per spec B across the whole active subtree. In unit/test_metrics_reduce.py assert (gross, parked, user_only, Actual) = (100, 10, 20, 70) minutes for parking [0,10), user approval [5,40) and CI [20,30). Assert (gross, closed_gap, Actual) = (30, 10, 20) minutes for acknowledged cycles [0,10) and [20,30) separated by reopen, with no exclusions. Reject child activity outside the parent cycle as a coverage gap unless explicitly excluded by an independent scope. Sum per-actor unions, union again across actors for wall engagement and check overlap by subtraction. Suppress unsafe ratios. Check permutation invariance against a hand-enumerated small timeline.

## #1202 — Enroll and recover scoped observations

- [ ] In usage test_metrics_capture.py simulate a disabled observer, missing pickup, conflicting replay, producer fork, lost acknowledgment, clock reversal, missing flush and a session changing scope. Assert replay retains the original timestamp and exactly one committed fact.
- [ ] Add U/effort/metrics_capture.py and U/effort/metrics_journal.py. Adapt existing session_watch.py enrollment and delivery_capture.py dispatch/recovery gates through a separate opt-in v2 adapter. Keep v1 fact kinds unchanged. At host acceptance bind authorized scope, observer, strategy pin and intended roster before dispatch. Emit explicit pause, workflow, in-flight and notification boundaries from host callbacks. Require independent channel acknowledgment. Unsupported hooks report gaps.
- [ ] Implement append(fact) returning stored, duplicate or quarantined. Commit sequence, predecessor and event identity atomically in private SQLite with unique producer/sequence and occurrence keys. Persist intents before effects. Recover from authenticated checkpoints, compare the expected terminal heads and retain missing ranges. Scope-switch by ending one binding and enrolling the next. Export only allowlisted records. Verify a canary message and native session path never leave the journal.

## #1203 — Reconstruct actor assignments

- [ ] In unit/test_metrics_roster.py verify one stream with positively evidenced nonexclusive engagement [0,8) and [5,10) contributes exactly 10 ms, a failed worker and distinct successor retain both histories, a reviewer needs no checkout and a delayed release restores the original end.
- [ ] Add M/roster.py with roster(plan, facts) returning effective assignments, gaps and handoff edges. Validate enrollment against authority, bind stable pseudonyms across retries and map parent, role, attempt and workspace. Apply start, suspend, resume, release, abandon and retry under producer order. Require predecessor release or an explicitly authorized overlap. Reject conflicting exclusive ownership.
- [ ] Partition each occupancy union by engagement, then evidenced waits, then residual. Separate in-flight operations from worker engagement. Verify conservation and test an isolated branch handed to a successor with missing and valid handoff receipts.

## #1204 — Check planned and observed strategy

- [ ] In unit/test_metrics_strategy.py feed identical board rows for six dependent units in one checkout and six concurrent assignments. Assert only independently evidenced allocations qualify. Reject circular prerequisites and retroactive strategy edits.
- [ ] Add M/strategy.py. Implement admit(plan, dispatch, predecessors) returning Decision and classify(plan, roster, activity) returning observed modes and drift. Require a signed or independently pinned revision before pickup, including parallel groups, owners, common gates and integration. Validate effective changes and isolate sequential, isolated parallel, staged and shared phases using handoffs and activity. Hold unsupported allocations. Test a prospective change midway through a cycle.

## #1205 — Conserve shared work

- [ ] In unit/test_metrics_shared.py expect one common review, zero unattended CI effort, two distinct billed attempts after a real retry and one after duplicate export. Test nested owners, a late receipt, an equal split without evidence and overlapping exclusive claims.
- [ ] Add M/shared.py. Implement allocate(tree, roster, contributions) returning unique owned slices, references and per-scope gaps. Locate the narrowest proven common ancestor at each effective revision. Resolve by original occurrence before aggregation. Require exact interval partition, token counts and cost ticks for explicit allocations, keeping any evidenced residual at the owner. Use the contract's opaque quantity records to avoid depending on #1206.
- [ ] Pass slices to #1201. Recompute inclusive unions from originals. Verify a reliable parent survives uncertain child allocation and no shared item reappears through a consumer reference.

## #1206 — Reconcile provider quantities and money

- [ ] In agent-cost test_metrics_prices.py and usage test_metrics_invocations.py cover Codex, Claude and Grok with independent sanitized field definitions and expected counts. For inclusive input 100 with 40 cached expect 60 new. For exclusive input 100 plus 40 cached expect 100 new. Reject negative remainders. Include cache creation, inclusive reasoning, concurrent calls, retries, shared reviews and duplicate exports.
- [ ] Add U/effort/metrics_invocations.py to normalize existing provider adapter records into invocation bytes with model, attempt, actor, assignment, source ID, start/end, quantity semantics and watermark. Add A/metrics_prices.py beside cost.py. Implement price(invocations, rate_pins, receipts) returning immutable quantity and amount records keyed by original contribution. Validate coverage against the expected invocation inventory. Associate price basis, effective interval, digest, currency and tier. Keep billed, reported and estimated amounts separate.
- [ ] Test ten new tokens at 2 USD per million yield 0.000020 USD estimated before any contractual rounding and no verified bill. Exercise missing prices, subscriptions, overlapping exports, partial quantities, incompatible currencies and a superseding correction. Verify unchanged timing and immutable prior output. Defer shared allocation to the Core join.

## #1207 — Integrate capture, close and recovery

- [ ] In unit/test_metrics_close.py inject failures before and after every durable intent, effect, receipt, terminal flush and report append. Assert one delivery per key, original receipt time, one immutable report per input set and explicit pending on uncertain sends. Exercise missing child attribution, absent pricing, missing verification, post-merge retry after issue closure and reopen after acknowledgment.
- [ ] Add M/service.py, M/close.py and M/store.py. Wire opt-in handlers in C/cli/dispatch.py and C/cli/deliver.py through M/service.py. Register a local command in C/cli/app.py via C/cli/metrics.py for enrollment, reconciliation, recovery and pinned export. Connect the authorized local host callback to #1202 before any scoped work, enforce #1204 on dispatch and consume #1203 assignments. Obtain native delivery proof from delivery/record.py and aggregate_source.py via the existing read boundary. Never manufacture a native Close. Keep pre-ack delivery proof independent of any later metric publication.
- [ ] Implement prepare(scope, proof, inventory) returning one disposition per dimension, with expected and observed producers, freshness, missing ranges, owner and recovery. Validate before success notification. Include required reviews and validation reruns. Validate #1206 bytes against the #1200 ports, authority and schema. Join by occurrence before #1205 allocation and #1201 reduction. Missing optional adapters produce explicit unsupported coverage while the host can still supply independent timing. Require an independently trusted terminal checkpoint for every producer relevant to a complete dimension.
- [ ] Implement advance(intent_key, sender, store) returning held, pending or sealed. Persist frozen inputs and intent before sending. Key by project, root, cycle and completion generation. Query the host by key on recovery. Only send on proven absence with host idempotency. Hold ambiguity. On channel receipt capture the original effective end, drain terminal facts, then atomically append a report with predecessor compare-and-swap and immutable manifest. A proven missing source may seal as a gap after disposition. An absent acknowledgment leaves the terminal clock pending. Corrections never trigger another send. Test concurrent recovery and mismatched receipt scope.
- [ ] Verify private checkout compatibility with and without each adapter. Write the operator sequence and expected failure reasons in tools/story_dashboard/capture.md. Existing dashboard v1 outputs retain their definition and must decline writes to v2-owned scopes. Expose the ownership check for #1208.

## #1208 — Stage projection and read back each field

- [ ] In github test_metrics_projection.py simulate stale and missing fields, historical rows, concurrent edits, interrupted paired writes, lost responses, replay and rollback. Assert 180 ms rounds to 0.0000 h, 540 ms to 0.0002 h, and the first still carries 180 ms. Assert no unsupported metric becomes numeric zero.
- [ ] Add G/metrics_projection.py and adapt project.py and host.py with a separate v2 mapping. Map Actual to delivery hours, Agent Effort to agent-hours and Cost to verified configured currency. Keep any rate estimate separate. Require report revision, per-field coverage and basis, pending/current state and an unchanged estimate. Preview diff and preimage before authority checks. Hold December 15 reconstructions and any missing or incompatible mapping. Use Decimal(ms) / 3600000 with sufficient precision and a single half-even quantization to 0.0001.
- [ ] Extend tools/story_dashboard/board_delivery.py and its tests/test_board_delivery.py to refuse legacy writes on v2 or unresolved ownership. Keep the standalone path independent of Core. Require scoped exclusive write authority and protected conditional updates. If the backend cannot guarantee safe writes, restrict to a controlled exclusive fixture or hold. Persist intent and pending revision first, verify each write from fresh reads and publish current last. Clear owned superseded values for unavailable dimensions under the same guard or hold. Keep independent complete measures visible with their own coverage. Assert a prior revision cannot be mistaken for current after failure. Restore only unchanged owned values, mark conflicts held and preserve the preimage.

## #1209 — Render the private timeline

- [ ] In viewer test_metrics_read.py and packages/aitm-viewer/web/tests/metrics.mjs exercise shared, parallel, staged and sequential timelines, missing assignment, changed price, stale revision and an injected private canary. Require keyboard traversal and readable text at every interval. Run npm test and npm run build in packages/aitm-viewer/web using the pinned toolchain.
- [ ] Add V/metrics_read.py and extend cli.py and local.py with an optional trusted sidecar. Verify scope, report digest, manifest and cutoff separately from the existing index schema. Reject mixed pins. Serve an allowlisted projection via the existing private snapshot route. Keep legacy rows distinctly labelled.
- [ ] Extend web/src/model.ts, metrics.ts, app.ts and web/style.css under packages/aitm-viewer. Present gross, closed gaps, parking, owner wait, Actual, engaged wall, agent-hours, overlap, occupancy, idle and unclassified lanes, CI, review, direct/shared/inclusive contributions, token splits and each cost basis. Provide formula, original ms, filters, estimate basis, coverage, cutoff and recovery details in text. Use a single time axis. Never infer savings. For 1 h worker then 1 h unattended CI assert 2 h Actual, 1 h engaged wall, 1 agent-hour and concurrency 0.5. Suppress ratios on missing, zero or mismatched denominators. Run build and keyboard smoke on the integrated assets.

## #1210 — Qualify real delivery paths

- [ ] Add unit/test_metrics_qualification.py and M/qualification.py. Implement compare(observations, report, board, viewer) returning a per-case verdict, deltas, reasons and evidence pins. Inject one missing release, altered receipt, stale display and a one-ms discrepancy at matched precision. Require failure for each unsupported claim. Never use the production reducer as its own oracle.
- [ ] Before runs, register observer authority, precision, expected actors and scopes. Secure authorized private runs and an isolated controlled board. Collect a sequential delivery, isolated concurrent workers with a dependency handoff, and a shared batch. Include approval while another actor continues, independent review, CI delay, interruption and post-merge retry across runs. Record original host pickup and channel acknowledgment, independent activity and assignment receipts, external CI and approval timestamps, provider quantities and available billing evidence. Hold if a required observer, authority or real scenario is unavailable.
- [ ] Build an independent worksheet from observer endpoints without importing production interval logic. Gross is last acknowledgment minus first pickup. Partition that span at every observed boundary. Count each segment outside accepted cycles as a closed gap. Inside cycles, count root parking first and flag in-flight work during parking as a conflict. Count remaining user-blocked segments as user-only only when no subtree engagement or in-flight work continues, including tools, validation, review and CI. Subtract closed gaps, parking and user-only time from gross exactly once to obtain Actual. Reject incomplete boundaries for a complete claim.
- [ ] Independently list distinct actors with positively bounded engagement in each in-scope segment. Add segment length once per such actor to effort and once to engaged wall if any qualify. An unattended job, idle assignment or pending review contributes no effort by itself. Compare gross, closed gaps, parked time, user-only time, Actual, individual effort, combined effort, engaged wall, unclassified gaps and overlap separately. Before live comparisons verify the worksheet on the 30/10/20 reopen and 100/10/20/70 parking cases from #1201 and the trailing CI case from #1209 (2 h Actual, 1 agent-hour, 1 h engaged wall, concurrency 0.5). Check token arithmetic and independently price known quantities. Compare exact source and report before rounding, then board readback and viewer at their stated precision. Preserve unresolved ordering as a gap. Require identical replay, correct held negative control and explicit unsupported billing where appropriate.
- [ ] Save sanitized identifiers, manifests, deviations, coverage, controls and verdict in planning .aitm/stories/012/1210/plan/qualification.md. Hand off timing fixtures to #257 and price fixtures to #259. No hosted activation. Hold epic acceptance on missing real proof.

## #1211 — Freeze estimator eligibility

- [ ] In history test_metrics_eligibility.py admit a synthetic authenticated pre-pickup 2 agent-hour estimate with 1.5 complete agent-hours in the test population. Reject retrospectively entered estimates, elapsed labels, ambiguous timing, cancelled placeholders, duplicate ancestry, shared allocations without proof and superseded revisions. Reproduce zero eligible #522 rows from pinned historical evidence. Missing corpus is a hold, never an empty success.
- [ ] Add H/metrics_eligibility.py beside normalize.py. Implement select(estimates, reports, cutoff, population_pin) returning selected IDs, exclusions by reason and a frozen selection digest. Require pre-work authority and final lineage at the cutoff, complete attributable effort, identical units, scope and population. Group related roots, contributors and descendants before holdout assignment. Prefer eligible roots, then deterministic disjoint descendants. Reject overlapping contributions and quarantine shared windows lacking independent evidence.
- [ ] Preserve immutable membership and holdout pins. A corrected receipt creates a new selection. Assert no cross-group leakage or mutation of a frozen evaluation. Isolate synthetic and historical cases from production. Export the eligibility contract to #523 without opening its sufficiency gate.

## Review focus and epic exit

| Risk | Required evidence |
|---|---|
| Missing input posing as zero | #1200–01 empty facts yield unknown, proven equal endpoints yield zero, incomplete roster yields partial observed work only. #1208 retains exact positive ms under rounded zero |
| Excessive deductions | #1201 and #1209 deduct only explicit user waits without concurrent work. Review queue and unattended CI remain in Actual |
| Apparent parallelism | #1203–05 compare identical board times with different assignment receipts. #1210 proves a real isolated handoff |
| Duplicate effects | #1206–08 replay a provider retry, lost acknowledgment and staged write with a competing revision |
| Historical contamination | #1208 protects December 15 rows. #1211 freezes related samples before evaluation |

- [ ] Integration owner compares accepted child revisions, delivery PRs, validations and coverage against all twelve requirements. Re-run the spec F matrix, legacy readers, optional absence and private viewer on the combined candidate. Verify #1210 and #1211 independently. Publish an epic reconciliation with source pins, scope, both clocks, formula inputs, shared work, costs, gaps and review receipts in planning .aitm/stories/011/1199/plan/reconciliation.md.
- [ ] Keep #523 blocked until all child deliveries and the epic reconciliation pass. Record remaining hosting and training gates separately. This plan ends at that handoff.
