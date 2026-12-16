# Delivery of #1202

[PR #1218](https://github.com/kburson/aitm/pull/1218) merged at 2026-12-16T17:12:01Z on [trunk](https://github.com/kburson/aitm/commit/038a875c433607beea835d96415065338cade132). The reviewed head `e9e80e53b168c1484b46eb5bb2957d57eab115e0` and landed tree both resolve to `7cf409e83191b9469aed7f4cecb76456ff9aca12`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49856665873) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49856665823) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49856235667) · [Effort portability](https://github.com/kburson/aitm/actions/runs/49855966315) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49855965594) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49855965620) · [Private history](https://github.com/kburson/aitm/actions/runs/49855965463) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49855965580) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49855965467) · [CI](https://github.com/kburson/aitm/actions/runs/49855965524)

Ancillary skipped runs: 49857211131.

GitHub issue closure was observed at 2026-12-16T17:18:21Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1202 | 6863153 | 100432 | 30847 | 815.814 | Unknown | Unknown |
| claude-1202-e9e80e53b168 | 658 | 66144 | 47046 | 343.413 | 0.7350978 | Unknown |
| claude-1202-f2c204e970fa | 658 | 46813 | 35323 | 262.069 | 0.5405438 | Unknown |
| Known subtotal | 6864469 | 213389 | 113216 | 1421.296 | Mixed bases | Unknown |

Partial timing through 2026-12-16T17:18:22.178Z. First worker task 2026-12-16T16:07:28.199Z through merge was 1.0758 elapsed hours. Direct worker and reviewer activity including signoff was 0.3948 agent-hours with 0.3948 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
