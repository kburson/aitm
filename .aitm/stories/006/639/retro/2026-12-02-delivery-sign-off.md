# Story #639 delivery sign-off

**Linked PR [#705](https://github.com/kburson/aitm/pull/705).** It merged to `trunk` at `4b7163822ac370011c2314aec8259a7356e6edf6`. The ordered parents are trusted base `63aac45d4e1c7a82dcd83183c1c75887c09f78e6` and approved head `cf6ca26076dd4e9923d925a59c641ee90ef3a3fd`. The landed tree `c474ad2ec4f2a75bec40903152311e720c15a605` matches the signed and reviewed test tree.

The branch was refreshed against the landed target. Its reviewed patch stayed byte-identical, and Claude approved the new tested tree. [Claude PR review](../attachments/2026-12-02-delivery/pr-705-claude-opus-5-5-review.md) · [Claude approval after base refresh](../attachments/2026-12-02-delivery/pr-705-base-recheck.md)

The 106 focused cases passed on macOS arm64 and Linux arm64 with **305/305 lines (100%)** and **106/106 branch exits (100%)** for `packages/aitm-core/src/aitm_core/verification/provision.py`. All 3 focused review mutations failed at their intended tests. [Focused evidence](../attachments/2026-12-02-delivery/focused-coverage.json) · [Mutation results](../attachments/2026-12-02-delivery/review-mutation-results.json)

All 13 pre-merge checks and 1 exact-commit `trunk` push workflows passed. [Trusted verifier](../attachments/2026-12-02-delivery/pr-705-premerge-final.json) · [Landed verification](../attachments/2026-12-02-delivery/pr-705-landed.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/47006532578)

## Agent Cost

| Agent or evidence scope | Reported request duration | Cached input tokens | New input tokens | Output tokens | Provider cost estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 implementation reviews | 3m 31.359s | 2,378 | 54,955 | 23,229 | $0.9046796 |
| Claude Opus 5.5 PR and base reviews | 0m 51.095s | 2,378 | 62,156 | 5,324 | $0.6041876 |
| **Observed Claude subtotal** | 4m 22.454s | 4,756 | 117,111 | 28,553 | $1.5088672 |

New input includes cache creation. Output includes provider-reported reasoning. Unrecorded agent effort and verified billing remain unknown. [Observed review usage](../attachments/2026-12-02-delivery/pr-705-claude-review-usage.json)

## Time measurements

| Measurement | Agent-hours | Basis |
| --- | ---: | --- |
| Estimate | 1.75 | Retrospective estimate from the original plan. Audit and planning 0.25, test design and implementation 1, and verification, review and delivery 0.5. |
| Actual | 0.3469 | Partial observed effort from story-specific Codex activity and Claude receipts. |

Dependency admission, tool and installer boundaries, environment storage, and offline workflow decisions. The planning record had no original numeric estimate. Shared work that could not be attributed to one story, standalone CI waits, and unrecorded activity are excluded from Actual. [Timing evidence](../attachments/timing/2026-12-02-focused-coverage-time-backfill.json) · [Original plan](../plan/2026-12-02-focused-plan.md)
