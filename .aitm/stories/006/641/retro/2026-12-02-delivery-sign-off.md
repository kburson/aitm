# Story #641 delivery sign-off

**Linked PR [#704](https://github.com/kburson/aitm/pull/704).** It merged to `trunk` at `410df038e4917c2220e3b3cce5340b2956e938f1`. The ordered parents are trusted base `acf80ccf7cf90d836b8184d9e9e9ee1aa73bdc7f` and approved head `02dbb876ce60d98bfaeea5cda5b32115bfcca935`. The landed tree `7757651e21e8f93caf4de3751766b59f322d93c8` matches the signed and reviewed test tree.

The branch was refreshed against the landed target. Its reviewed patch stayed byte-identical, and Claude approved the new tested tree. [Claude PR review](../attachments/2026-12-02-delivery/pr-704-claude-opus-5-5-review.md) · [Claude approval after base refresh](../attachments/2026-12-02-delivery/pr-704-base-recheck.md)

The 52 focused cases passed on macOS arm64 and Linux arm64 with **166/166 lines (100%)** and **52/52 branch exits (100%)** for `packages/aitm-core/src/aitm_core/index/build.py`. All 2 focused review mutations failed at their intended tests. [Focused evidence](../attachments/2026-12-02-delivery/focused-coverage.json) · [Mutation results](../attachments/2026-12-02-delivery/review-mutation-results.json)

All 13 pre-merge checks and 1 exact-commit `trunk` push workflows passed. [Trusted verifier](../attachments/2026-12-02-delivery/pr-704-premerge-final.json) · [Landed verification](../attachments/2026-12-02-delivery/pr-704-landed.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/47007836814)

## Agent Cost

| Agent or evidence scope | Reported request duration | Cached input tokens | New input tokens | Output tokens | Provider cost estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 implementation reviews | 4m 16.052s | 5,160 | 63,663 | 29,173 | $1.0937720 |
| Claude Opus 5.5 PR and base reviews | 0m 39.579s | 2,378 | 39,774 | 3,992 | $0.3984916 |
| **Observed Claude subtotal** | 4m 55.631s | 7,538 | 103,437 | 33,165 | $1.4922636 |

New input includes cache creation. Output includes provider-reported reasoning. Unrecorded agent effort and verified billing remain unknown. [Observed review usage](../attachments/2026-12-02-delivery/pr-704-claude-review-usage.json)

## Time measurements

| Measurement | Agent-hours | Basis |
| --- | ---: | --- |
| Estimate | 1.25 | Retrospective estimate from the original plan. Audit and planning 0.25, test design and implementation 0.5, and verification, review and delivery 0.5. |
| Actual | 0.3407 | Partial observed effort from story-specific Codex activity and Claude receipts. |

A smaller target with projection, in-memory SQLite rollback, and atomic generation publication. The planning record had no original numeric estimate. Shared work that could not be attributed to one story, standalone CI waits, and unrecorded activity are excluded from Actual. [Timing evidence](../attachments/timing/2026-12-02-focused-coverage-time-backfill.json) · [Original plan](../plan/2026-12-02-unit-coverage-plan.md)
