# Delivery of #1210

[PR #1227](https://github.com/kburson/aitm/pull/1227) merged at 2026-12-16T22:57:22Z on [trunk](https://github.com/kburson/aitm/commit/0edce47af26f6db957664cc97a36cd3062af9ca2). The reviewed head `38338f8a47bf45bc0687f0052d6da1a3de41a2e6` and landed tree both resolve to `5bc178c7f0e935fb68183d11d0121e81f5ef9b53`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49926821471) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49926821478) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49926320278) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49926320447) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49926320455) · [Private history](https://github.com/kburson/aitm/actions/runs/49926320437) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49926320386) · [CI](https://github.com/kburson/aitm/actions/runs/49926320329)

Ancillary skipped runs: 49927330362.

Source delivery only. The issue remains open pending [live qualification](../plan/qualification.md). No authenticated delivery suite was available.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1210 | 3100314 | 70940 | 20114 | 503.053 | Unknown | Unknown |
| claude-1210-38338f8a47bf | 658 | 53509 | 31630 | 238.29 | 0.5303978 | Unknown |
| Known subtotal | 3100972 | 124449 | 51744 | 741.343 | Mixed bases | Unknown |

Partial timing through 2026-12-16T23:03:26.804Z. First worker task 2026-12-16T22:24:38.311Z through merge was 0.5455 elapsed hours. Direct worker and reviewer activity including signoff was 0.2059 agent-hours with 0.2059 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
