# Story #640 delivery sign-off

**Linked PR [#706](https://github.com/kburson/aitm/pull/706).** It merged to `trunk` at `acf80ccf7cf90d836b8184d9e9e9ee1aa73bdc7f`. The ordered parents are trusted base `4b7163822ac370011c2314aec8259a7356e6edf6` and approved head `a52ce2628a974ede0249adec5825a28dbfd80fe0`. The landed tree `a2d2fb016a21c9ea1ed25e84b5b6e912fb9628dd` matches the signed and reviewed test tree.

The branch was refreshed against the landed target. Its reviewed patch stayed byte-identical, and Claude approved the new tested tree. [Claude PR review](../attachments/2026-12-02-delivery/pr-706-claude-opus-5-5-review.md) · [Claude approval after base refresh](../attachments/2026-12-02-delivery/pr-706-base-recheck.md)

The 106 focused cases passed on macOS arm64 and Linux arm64 with **223/223 lines (100%)** and **80/80 branch exits (100%)** for `packages/aitm-core/src/aitm_core/verification/capture.py`. All 6 focused review mutations failed at their intended tests. [Focused evidence](../attachments/2026-12-02-delivery/focused-coverage.json) · [Mutation results](../attachments/2026-12-02-delivery/review-mutation-results.json)

All 13 pre-merge checks and 1 exact-commit `trunk` push workflows passed. [Trusted verifier](../attachments/2026-12-02-delivery/pr-706-premerge-final.json) · [Landed verification](../attachments/2026-12-02-delivery/pr-706-landed.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/47007100042)

## Agent Cost

| Agent or evidence scope | Reported request duration | Cached input tokens | New input tokens | Output tokens | Provider cost estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 implementation reviews | 4m 56.670s | 5,160 | 86,683 | 31,640 | $1.3272720 |
| Claude Opus 5.5 PR and base reviews | 0m 54.123s | 2,378 | 54,600 | 5,480 | $0.5468596 |
| **Observed Claude subtotal** | 5m 50.793s | 7,538 | 141,283 | 37,120 | $1.8741316 |

New input includes cache creation. Output includes provider-reported reasoning. Unrecorded agent effort and verified billing remain unknown. [Observed review usage](../attachments/2026-12-02-delivery/pr-706-claude-review-usage.json)

## Time measurements

| Measurement | Agent-hours | Basis |
| --- | ---: | --- |
| Estimate | 1.5 | Retrospective estimate from the original plan. Audit and planning 0.25, test design and implementation 0.75, and verification, review and delivery 0.5. |
| Actual | 0.3154 | Partial observed effort from story-specific Codex activity and Claude receipts. |

Pinned source observations, bounded input reads, export staging and applicability with existing mock seams. The planning record had no original numeric estimate. Shared work that could not be attributed to one story, standalone CI waits, and unrecorded activity are excluded from Actual. [Timing evidence](../attachments/timing/2026-12-02-focused-coverage-time-backfill.json) · [Original plan](../plan/2026-12-02-unit-coverage-plan.md)
