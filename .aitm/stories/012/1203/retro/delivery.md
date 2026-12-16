# Delivery of #1203

[PR #1219](https://github.com/kburson/aitm/pull/1219) merged at 2026-12-16T17:52:38Z on [trunk](https://github.com/kburson/aitm/commit/7b38980b7d39aea278f59d60becf2874c8524a04). The reviewed head `13a0ecb0302119b2d1fcd7152222d496f0d358c3` and landed tree both resolve to `9807966442687567bf75682ac937d1c953fa98f0`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49865383916) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49865383764) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49864632788) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49864632777) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49864632854) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49864632844) · [Private history](https://github.com/kburson/aitm/actions/runs/49864632837) · [CI](https://github.com/kburson/aitm/actions/runs/49864632896)

Ancillary skipped runs: 49865933200.

GitHub issue closure was observed at 2026-12-16T17:59:21Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1203 | 1271887 | 44736 | 10758 | 278.986 | Unknown | Unknown |
| claude-1203-13a0ecb03021 | 658 | 41648 | 29272 | 220.065 | 0.4593738 | Unknown |
| Known subtotal | 1272545 | 86384 | 40030 | 499.051 | Mixed bases | Unknown |

Partial timing through 2026-12-16T17:59:22.591Z. First worker task 2026-12-16T17:19:05.074Z through merge was 0.5591 elapsed hours. Direct worker and reviewer activity including signoff was 0.1386 agent-hours with 0.1386 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
