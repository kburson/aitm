# Delivery of #1205

[PR #1221](https://github.com/kburson/aitm/pull/1221) merged at 2026-12-16T18:34:41Z on [trunk](https://github.com/kburson/aitm/commit/bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7). The reviewed head `bd2182ffc2de90a8b230c8a42c3eef99c5de36af` and landed tree both resolve to `2ead902ac38d0bbc070b8287ff1f767b7e3922a1`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49874291553) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49874291676) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49873828683) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49873546090) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49873521543) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49873521617) · [Private history](https://github.com/kburson/aitm/actions/runs/49873521614) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49873521616) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49873521645) · [CI](https://github.com/kburson/aitm/actions/runs/49873521667)

Ancillary skipped runs: 49874763039.

GitHub issue closure was observed at 2026-12-16T18:41:03Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1205 | 5171143 | 64330 | 14793 | 460.091 | Unknown | Unknown |
| claude-1205-bd2182ffc2de | 658 | 56441 | 31642 | 236.974 | 0.5422458000000001 | Unknown |
| Known subtotal | 5171801 | 120771 | 46435 | 697.065 | Mixed bases | Unknown |

Partial timing through 2026-12-16T18:41:04.927Z. First worker task 2026-12-16T18:00:04.344Z through merge was 0.5768 elapsed hours. Direct worker and reviewer activity including signoff was 0.1936 agent-hours with 0.1898 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
