# Delivery of #1208

[PR #1224](https://github.com/kburson/aitm/pull/1224) merged at 2026-12-16T21:59:30Z on [trunk](https://github.com/kburson/aitm/commit/14c714efeba50eeb256dec5bb2438f13650aaa7c). The reviewed head `7de9db0d3d85e15f19cc35280453e6ca91566416` and landed tree both resolve to `1613d197b2c2cae2c80ca8cd1b004c6be2975b06`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49916158837) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49916158689) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49915556447) · [Private history](https://github.com/kburson/aitm/actions/runs/49915377691) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49915377771) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49915377790) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49915377605) · [CI](https://github.com/kburson/aitm/actions/runs/49915377814) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49915378015)

Ancillary skipped runs: 49916610453.

GitHub issue closure was observed at 2026-12-16T22:05:57Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1208 | 2587389 | 76701 | 16049 | 401.287 | Unknown | Unknown |
| claude-1208-7de9db0d3d85 | 658 | 49057 | 26376 | 198.184 | 0.4600498 | Unknown |
| claude-1208-e28386f461e2 | 658 | 44665 | 15728 | 121.572 | 0.3360018 | Unknown |
| Known subtotal | 2588705 | 170423 | 58153 | 721.043 | Mixed bases | Unknown |

Partial timing through 2026-12-16T22:05:58.613Z. First worker task 2026-12-16T21:21:14.212Z through merge was 0.6377 elapsed hours. Direct worker and reviewer activity including signoff was 0.2003 agent-hours with 0.2003 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
