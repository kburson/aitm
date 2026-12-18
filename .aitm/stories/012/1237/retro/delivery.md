# #1237 · Delivery retrospective

Date: 2026-12-17
Cycle: #1237 manual bootstrap, Planning to GitHub closure
Outcome: delivered
Evidence: [PR #1242](https://github.com/kburson/aitm/pull/1242) · [merge](https://github.com/kburson/aitm/commit/bcd4add840a0a04f216a9e9d0780f46278e8aca4) · [review decisions](../plan/reviews/implementation.md) · [trusted verifier](verified-pr.json) · [Agent Cost](agent-cost.md)
Gaps: partial reconstructed timing, unverified billing and no configured Project Disposition options. Exclude these metrics from training.
Lessons: Test the exit and entry of a reopen together. Retained proof must survive later workflow changes. A crash between provider confirmation and local persistence calls for a fresh observation before deciding whether another send is safe.

## Signoff and scope

Codex, acting under the owner's delegated delivery request, accepted the candidate after Grok 4.7 review, candidate qualification and authenticated CI. The first three implementation reviews covered complete trees. The fourth accepted the remaining delta. The trusted verifier ran from clean target 34bfe4994817853fdcf930a6446b506b505dee48. Merge parents are that target and 57b76f6b41da0e582dbc13d89fec5dd18ae1f12a. The merge tree matches reviewed and tested tree 615edc26a32de84ac86d946540dee956fab219ee.

Fresh installs get all fourteen guards. Existing installations opt in through workflow configuration. This delivery qualifies the controlled provider only. It does not enable live provider operations, rewrite existing workflows or perform a historical backfill. GitHub issue and board updates here are the manual closeout of #1237.

## Verification

- Local Core unit suite passed 4,851 tests. The provider suite passed 121 with newly installed candidate wheels. The packaged CLI walk passed through signoff, all fourteen decisions and replay. Ruff checks and formatting passed.
- [PR Core CI](https://github.com/kburson/aitm/actions/runs/50186636813) · [PR provider](https://github.com/kburson/aitm/actions/runs/50186636754) · [coverage and integration cap](https://github.com/kburson/aitm/actions/runs/50186636744) · [authenticated gate](https://github.com/kburson/aitm/actions/runs/50186636748). The final candidate had 29 successful checks and five skips.
- The [operator checklist](https://github.com/kburson/aitm/blob/bcd4add840a0a04f216a9e9d0780f46278e8aca4/docs/learn/housekeeping.md) explains adoption, partial evidence and recovery.

## Manual closeout

Planning at 2026-12-17T22:56:03Z was reconstructed from the accepted plan commit. GitHub recorded closure at 2026-12-17T23:59:33Z. Actual is 3,810 seconds divided by 3,600, rounded once to 1.0583 hours. This elapsed window includes CI and reviews. Coverage is Partial for delivery review only. No native runtime clock or receipt is implied.

Size L and the board's preliminary six agent-hours are preserved. The [implementation plan](../plan/implementation.md) separately allowed fourteen agent-hours for planning. Neither estimate is the elapsed delivery clock. GitHub marked the issue completed. The Disposition field has zero options. The recorded disposition is delivered. Cost stays blank because the complete price is unknown.

The [check inventory](pr-checks.json) covers the final PR. An earlier optional local all-Core run started on the superseded candidate. It was stopped after 4,747 passes and one skip when the final hosted suites and packaged checks had passed. It is excluded from qualification.

## Final readback

GitHub reported Closed, reason Completed. Project 24 reported Done, L, estimate 6, Actual 1.0583, Partial coverage and exactly one linked PR, merged #1242 at bcd4add84. The issue body matched the saved closeout and cost table. No child issues, blockers or dependents were reported. Board Cost and Disposition remain blank for the reasons above.

Ten [observed merge workflows](post-merge.json) succeeded, including [push CI](https://github.com/kburson/aitm/actions/runs/50188175026), [provider tests](https://github.com/kburson/aitm/actions/runs/50188175019), [coverage publication](https://github.com/kburson/aitm/actions/runs/50188775569) and [deferred sweep reconciliation](https://github.com/kburson/aitm/actions/runs/50188775693). A further [reconciliation trigger](https://github.com/kburson/aitm/actions/runs/50189180518) was skipped.
