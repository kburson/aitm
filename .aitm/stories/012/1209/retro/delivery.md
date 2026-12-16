# Delivery of #1209

[PR #1225](https://github.com/kburson/aitm/pull/1225) merged at 2026-12-16T22:16:21Z on [trunk](https://github.com/kburson/aitm/commit/083e544de584f0bddaca93f3b9c9e531a0060432). The reviewed head `942ad693c30a326658ab21711801d0b14da7e829` and landed tree both resolve to `4446757abc6d79c30d254b890487059b69c16496`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49919980729) · [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49919582274) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49919582589) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49918886109) · [Private history](https://github.com/kburson/aitm/actions/runs/49918717042) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49918716834) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49918717238) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49918717133) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49918717154) · [CI](https://github.com/kburson/aitm/actions/runs/49918716943)

Ancillary skipped runs: 49920097162.

GitHub issue closure was observed at 2026-12-16T22:23:58Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1209 | 4796187 | 85340 | 19791 | 509.93 | Unknown | Unknown |
| claude-1209-942ad693c30a | 658 | 51130 | 21830 | 163.58 | 0.4228818 | Unknown |
| Known subtotal | 4796845 | 136470 | 41621 | 673.51 | Mixed bases | Unknown |

Partial timing through 2026-12-16T22:23:59.360Z. First worker task 2026-12-16T21:21:22.165Z through merge was 0.9163 elapsed hours. Direct worker and reviewer activity including signoff was 0.1871 agent-hours with 0.1871 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
