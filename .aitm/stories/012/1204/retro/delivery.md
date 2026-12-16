# Delivery of #1204

[PR #1220](https://github.com/kburson/aitm/pull/1220) merged at 2026-12-16T19:38:27Z on [trunk](https://github.com/kburson/aitm/commit/f0ef06ed3959de557d4f419bfdea2dd3849c7682). The reviewed head `bf99c195543ed2322940019ea7a128b015d636c8` and landed tree both resolve to `12ce2cd80e07f3a37b2ce8907f821cfe2fcf928a`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49887681294) · [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49887506886) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49887506770) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49887068919) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49886870892) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49886870897) · [Private history](https://github.com/kburson/aitm/actions/runs/49886871045) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49886870827) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49886870867) · [CI](https://github.com/kburson/aitm/actions/runs/49886870992)

Ancillary skipped runs: 49887988643.

GitHub issue closure was observed at 2026-12-16T19:44:05Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1204 | 4664263 | 93660 | 21303 | 568.922 | Unknown | Unknown |
| claude-1204-2a5eac677b89 | 658 | 43698 | 19681 | 144.036 | 0.3716638 | Unknown |
| claude-1204-31da6199d547 | 658 | 48475 | 29414 | 217.391 | 0.48810180000000003 | Unknown |
| claude-1204-bf99c195543e | 658 | 55657 | 30167 | 220.666 | 0.5243598 | Unknown |
| Known subtotal | 4666237 | 241490 | 100565 | 1151.015 | Mixed bases | Unknown |

Partial timing through 2026-12-16T19:44:06.142Z. First worker task 2026-12-16T17:59:57.045Z through merge was 1.6417 elapsed hours. Direct worker and reviewer activity including signoff was 0.3197 agent-hours with 0.3197 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
