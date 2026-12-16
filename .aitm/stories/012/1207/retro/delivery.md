# Delivery of #1207

[PR #1223](https://github.com/kburson/aitm/pull/1223) merged at 2026-12-16T21:14:54Z on [trunk](https://github.com/kburson/aitm/commit/dff49a53ee15022f213ae160bc7c1841fce10970). The reviewed head `e2cf77b8d013e61d70a8570857d5875a895d3844` and landed tree both resolve to `5f37bbd9f3b7489ea9ed77d2c743fd9204d889d8`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49907217919) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49907217957) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49906596168) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49906595938) · [Private history](https://github.com/kburson/aitm/actions/runs/49906596083) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49906595932) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49906596276) · [CI](https://github.com/kburson/aitm/actions/runs/49906595959)

Ancillary skipped runs: 49907677061.

GitHub issue closure was observed at 2026-12-16T21:20:26Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1207 | 19979148 | 216731 | 52347 | 1361.044 | Unknown | Unknown |
| claude-1207-b68b9d1a1145 | 658 | 92726 | 31978 | 239.204 | 0.6907458 | Unknown |
| claude-1207-e2cf77b8d013 | 658 | 104839 | 53593 | 382.593 | 0.9553478 | Unknown |
| Known subtotal | 19980464 | 414296 | 137918 | 1982.841 | Mixed bases | Unknown |

Partial timing through 2026-12-16T21:20:27.076Z. First worker task 2026-12-16T20:10:43.901Z through merge was 1.0695 elapsed hours. Direct worker and reviewer activity including signoff was 0.5508 agent-hours with 0.5508 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
