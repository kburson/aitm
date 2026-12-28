# Story #637 delivery sign-off

[PR #702](https://github.com/kburson/aitm/pull/702) merged to `trunk` at `c8b149af13129fd64a323fe0207e035627602fb2`. The ordered parents are the trusted base `cd6603aefcfe8403a1c962a94d604e8516a590d6` and approved head `a0b91406667d9ad6436dadeb22aeaa82d198a702`. The landed tree `31cd390c1ebf087a9e204b03e45cd81bd2b33cb5` matches the source reviewed by Claude and the attested synthetic merge `5a3a43bdcd6338f0c55915c9bae5eb1376405e2e`.

Claude Opus 5.5 approved the exact head with zero blockers. The final tests verify runtime validation, process evidence, service ownership, custody around recovery and prune, and retention of journals and backups when custody is lost. Isolated source perturbations triggered their intended assertions in all 18 cases. Production source is byte-identical to the base relative to this story. The catalog adds 232 portable fast-unit cases and preserves its existing entries. [Claude approval](../attachments/2026-12-02-delivery/claude-rereview-a0b91406.md) · [Mutation controls](../attachments/2026-12-02-delivery/claude-review-controls.json)

The 253 selected installer unit tests passed on both macOS arm64 and Linux arm64. Each run recorded **701/701 lines (100%)** and **244/244 branch exits (100%)** in `install.py`. The same 21 baseline cases are included in the final selection. [Installer-only coverage and node IDs](../attachments/2026-12-02-delivery/claude-approved-installer-evidence-a0b91406.json)

All 14 hosted PR checks passed. The trusted verifier authenticated the exact base and head and matched the attested tree to the reviewed tree. The exact landed commit passed the `trunk` CI and Effort portability push workflows. [Trusted verifier](../attachments/2026-12-02-delivery/pr-702-trusted-verifier.json) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/46981890067) · [Trunk Effort portability](https://github.com/kburson/aitm/actions/runs/46981890256)

## Agent Cost

| Agent or evidence scope | Reported request duration | Cached input tokens | New input tokens | Output tokens | Provider cost estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation, independent reviews, and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 initial review | 4m 44.676s | 658 | 81,282 | 30,783 | $1.2660396 |
| Claude Opus 5.5 first re-review | 1m 03.624s | 658 | 14,910 | 6,872 | $0.2568436 |
| Claude Opus 5.5 final re-review | 0m 11.812s | 1,720 | 5,132 | 1,070 | $0.062792 |
| **Claude review subtotal** | **6m 00.112s** | 3,036 | 101,324 | 38,725 | **$1.5856752** |

The Claude CLI reported the three request durations and estimated costs. New input includes cache creation. Output includes provider-reported reasoning. Observed story effort and verified billing remain unknown. [Usage evidence](https://github.com/kburson/aitm/blob/588020311ab03929b6fb20d6933b0eec7f6f718d/.aitm/stories/006/637/attachments/2026-12-02-delivery/claude-review-usage.json)
