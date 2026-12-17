**Superseded checkpoint** · [Final private qualification](live.md)

# #1210 controlled reconciliation and live qualification

**Live HOLD.** Zero authenticated runs. The private checkout has no registered live host, independent channel observer or authenticated run inventory. Sequential delivery, isolated concurrent delivery with dependency handoff, and shared batch all remain unqualified. Live approval concurrent with work, independent review, CI delay, interruption, post-merge retry, receipt completeness and billing remain unproven. No hosted publication or training clearance. Keep #1199 acceptance and #523 blocked.

**Controlled PASS, including expected negative holds.** Synthetic UTC millisecond observations only. No historical sample, elapsed proxy, modeled savings or real provider claim. The worksheet counts elementary segments independently from production reducers. Deltas are observed minus expected. The #1207 Host fixture schedule supplies expected timestamps independently of the report. Readback used sealed #1207 exports, #1208 exclusive in-memory publish/current/rollback and #1209 private project() output on base 083e544de584f0bddaca93f3b9c9e531a0060432. All four replay comparisons repeated identically.

| Case | Independent expectation | Readback and disposition |
| --- | --- | --- |
| root | Pickup 10, channel ack 18000010, Actual 18000000 ms | 5.0000 h, 16 zero numeric deltas, PASS |
| child | Pickup 10, consumer handoff 3600010, Actual 3600000 ms | 1.0000 h, 16 zero numeric deltas, PASS |
| billed | Root timing plus 10 new tokens and USD 0.000020 billed | 5.0000 h, 18 zero numeric deltas, PASS. Cost absent because usage cutoff 25 differs from report cutoff 18000010 |
| partial | Same schedule as root, missing checkpoint | HOLD as required. No verified Actual or effort, no board numbers, no numeric deltas |

For the three positives, gross equals Actual. Closed gap, parking, owner wait, idle and overlap are zero. One actor occupied [11,21), engaged [12,20), leaving 2 ms unclassified. Effort 8 agent-ms, engaged wall 8 ms, board 0.0000 agent-hours. Review [22,23) and validation [24,25) add no engagement. No timing substitution for unknown usage. All four viewer payloads checked (26, 26, 35 and 26 measures in table order). Estimated and reported money unavailable throughout. Verified billed unavailable outside the controlled billed example.

## SHA-256 pins

- root report `703a0a6a2cef5216cc279629c86ce3dcc55b7bc0db18130db55c75b25a1ad9b8`, manifest `fee4c98c1582771dfaeb8c6eeecc3609967ecfbb36c5850cdb758e80c582d432`, worksheet receipts `51439f64992debf1ce4aa04f3b0bd269cabfa63c1f05847d21520a5c852cc3b8`
- child report `7568b6e9cbe27b5c7c18a9c8a41114807d9caec30b8f2e275a9ffd3aa8209931`, manifest `b75fdcded1a5391cef317040b2e2a3a1be5af61d898b40252a0e7a1f75e819de`, worksheet receipts `44831b7caee5a9ed36c5c248eb4134bdb1557eac31f3033f945156120dd59a00`
- partial report `2d030bb0ecfbc9c4c652b369fd868aae3c42794560cde1e2186de269ba8b466c`, manifest `ad7329b891a3fa9846cecea30d097a37b92ee204bc5d2f85e86e32bc683a23a6`, worksheet receipts `51439f64992debf1ce4aa04f3b0bd269cabfa63c1f05847d21520a5c852cc3b8`
- billed report `bdd8867d23f71e4e7d2f73f07e101ad413bdd96b8984954e3970fe3f7c51d1b5`, manifest `5bec3f6809b766507001bf68f75d63a4a9dd697122b69c952ea54e32df7ddcb1`, worksheet receipts `bccea4eec5ff2f5e887ba12a7eacb10e0f2543bb52931ea26a5d98dfbb8b0af4`

## Controls and fixture handoff

- #257 timing controls use Core unit/test_metrics_qualification.py. For six 1 h actors, (Actual h, agent-hours, engaged h, concurrency) equals (6,6,6,1), (3,6,3,2) and (1,6,1,6). A half-hour concurrent coordinator gives (1,6.5,1,6.5). Trailing CI gives (2,1,1,0.5). The 100 min case deducts 10 parked and 20 user-only, giving 70. Reopen gives 30 gross, 10 closed, 20 Actual. Both child-only exclusions leave the parent at 100. Shared batch gives one root hour and six unknown children. Half-even 180 and 540 ms give 0.0000 and 0.0002 h.
- #259 price controls use test_receipts in the same file. 100 inclusive input less 40 cached gives 60 new including 10 writes. 20 output includes 7 reasoning. Total 120. Per-million rates 1 cached, 2 ordinary new, 3 writes, 4 output give 0.000250. Ten ordinary new at 2 give 0.000020. Missing prices preserve timing. Neither estimate is a bill.
- Missing release or acknowledgment, ambiguous order, parked work, altered or conflicting receipts, stale display, unsupported attribution and +1 ms effort all held. Exact duplicates do not change totals.

## Private operator sequence

1. Use a pinned private checkout and Core environment. Run `PYTHONPATH=packages/aitm-core/src python -m pytest -q packages/aitm-core/tests/unit/test_metrics_qualification.py`. Stop on any mismatch. Do not use the product reducer to populate expected values.
2. Prior to any future authorized real run, separately register observer identity and scope tree, ordered millisecond precision, actor order for viewer aliases, expected assignments, receipts, currency and pricing basis. Pin host pickup, verification, channel or consumer acknowledgment and terminal completeness independently. Require disjoint authenticated provider records and external CI and approval timestamps. Preserve originals privately.
3. Build Evidence from Cycle, Span and Usage in aitm_core.metrics.qualification. Use stable IDs, bounded assignments through release and inclusive token semantics. Pin Evidence.digest() separately before comparing readbacks. Supply Observations with those trusted pins, ordered actors, measured story first and its descendants, cutoffs and origin. Compare sealed report bytes, dict(current(plan, controlled_board)) and the local project() timeline via compare(observations, report, board, viewer). Inspect reasons, unsupported dimensions and deltas. Re-read after replay and require the same result.
4. Only an independently trusted host may supply the optional Authority. Its verified(run) lookup must authenticate the original enrollment before pickup, the exact run origin, scope, ordered actors, assignment inventory, provider receipts, observer and endpoint authority, terminal completeness, cutoff and fresh readbacks. Return a Registration binding case_digest(observations, report, board, viewer) to those authenticated sources. Require a common signed-off suite receipt for the passing F matrix, negative controls and replay on this build. Verify each scenario and control receipt independently, including isolation and dependency handoff for the parallel run. Never derive authorization from the payload being tested.
5. Use qualify(cases, authority=trusted_registry) on the original four-tuples. The aggregate independently rechecks the cases, requires distinct evidence for sequential, isolated_parallel and shared_batch, and checks receipt coverage for concurrent_approval, ci_delay, independent_review, interruption and post_merge_retry. A case verdict alone cannot satisfy the suite. No authority is configured here. Missing authority, reused evidence, mixed suite pins, changed readbacks, late registration, historical inputs and incomplete sets remain held. Synthetic registry unit tests exercise the acceptance path only and are excluded from the actual verdict.

Core verification at 6cdaa7969ce7270063b823a7019541bb5893045b passed 26 focused tests, 390/391 lines and 186/188 branches in qualification.py, 4738 full Core unit tests in 30.60 seconds, Ruff lint and changed-file format checks. No new integration tests. Controlled readbacks repeated at this revision. No real runs.

## Final reviewed candidate

Repeated the four checks on head `38338f8a47bf45bc0687f0052d6da1a3de41a2e6`, tree `5bc178c7f0e935fb68183d11d0121e81f5ef9b53`, against trunk `3c599d54ed2d3e126e676d466020821120fcbb9f`. The merged #1208 board and #1209 viewer sources are identical to the base. All 4,738 Core unit tests passed on the combined revision. The manual run reverified the four pinned exports, exercised publish, current, project and rollback, then compared each original readback twice. Results matched the table, with zero differences across 50 numeric comparisons and the expected incomplete HOLD.

The billed case adds nine direct measures alongside the nine inclusive usage and cost measures. They cover cached input, new input, output, cache writes, reasoning, token total, billed, estimated and reported amounts. The direct receipt adds a view of the same invocation. Never sum these two views. Timing remains unchanged.

This cross-package run depends on locally retained synthetic exports and a manual driver. The in-repo unit tests construct board and viewer dictionaries, so they cannot independently detect key drift in current() or project(). Repeat the manual readback when either changes. The billed control exercises mismatched cutoffs. A positive equal-cutoff Cost readback is still a coverage gap. No live qualification follows from this result.

Live latency from source observation to publication and readback remains unmeasured. No independently timestamped channel or publication receipts were available. Capture those timestamps on each enrolled run. The controlled comparison covers inclusive measures. Verify actor independence, interruption, post-merge retry and scope attribution against external records before signoff. See [review notes](reviews/claude-38338f8a47bf.md) for remaining limitations.
