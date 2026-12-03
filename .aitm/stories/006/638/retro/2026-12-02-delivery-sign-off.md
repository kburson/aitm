# Story #638 delivery sign-off

**Linked PR [#703](https://github.com/kburson/aitm/pull/703).** It merged to `trunk` at `63aac45d4e1c7a82dcd83183c1c75887c09f78e6`. The ordered parents are trusted base `c8b149af13129fd64a323fe0207e035627602fb2` and approved head `087384f317ddbe25d79dd7eb8b461017eed28672`. The landed tree `8c66d583f8ce270d9f5d6202bb6ca91f110aca1e` matches the signed and reviewed test tree.

Claude approved the exact pull request diff. [Claude PR review](../attachments/2026-12-02-delivery/pr-703-claude-opus-5-5-review.md)

The 123 focused cases passed on macOS arm64 and Linux arm64 with **363/363 lines (100%)** and **116/116 branch exits (100%)** for `packages/aitm-usage/src/aitm_usage/backup.py`. All 8 focused review mutations failed at their intended tests. [Focused evidence](../attachments/2026-12-02-delivery/focused-coverage.json) · [Mutation results](../attachments/2026-12-02-delivery/review-mutation-results.json)

All 14 pre-merge checks and 2 exact-commit `trunk` push workflows passed. [Trusted verifier](../attachments/2026-12-02-delivery/pr-703-premerge-final.json) · [Landed verification](../attachments/2026-12-02-delivery/pr-703-landed.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/47005789825) · [Trunk Effort portability](https://github.com/kburson/aitm/actions/runs/47005789633)

## Agent Cost

| Agent or evidence scope | Reported request duration | Cached input tokens | New input tokens | Output tokens | Provider cost estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 implementation reviews | 3m 40.977s | 6,880 | 100,375 | 23,239 | $1.2691240 |
| Claude Opus 5.5 PR and base reviews | 0m 22.324s | 658 | 55,384 | 2,302 | $0.4892356 |
| **Observed Claude subtotal** | 4m 03.301s | 7,538 | 155,759 | 25,541 | $1.7583596 |

New input includes cache creation. Output includes provider-reported reasoning. Unrecorded agent effort and verified billing remain unknown. [Observed review usage](../attachments/2026-12-02-delivery/pr-703-claude-review-usage.json)

## Time measurements

| Measurement | Agent-hours | Basis |
| --- | ---: | --- |
| Estimate | 2 | Retrospective estimate from the original plan. Audit and planning 0.25, test design and implementation 1.25, and verification, review and delivery 0.5. |
| Actual | 0.5007 | Partial observed effort from story-specific Codex activity and Claude receipts. |

Bundle authenticity, publication and native custody, and restore/replay policy require three distinct test boundaries. The planning record had no original numeric estimate. Shared work that could not be attributed to one story, standalone CI waits, and unrecorded activity are excluded from Actual. [Timing evidence](../attachments/timing/2026-12-02-focused-coverage-time-backfill.json) · [Original plan](../plan/2026-12-02-focused-backup-plan.md)
