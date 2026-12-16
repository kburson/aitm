# Delivery of #1201

[PR #1217](https://github.com/kburson/aitm/pull/1217) merged at 2026-12-16T17:34:18Z on [trunk](https://github.com/kburson/aitm/commit/cf36a1947a35a6170ce10829436348cdbac5a610). The reviewed head `63b16e15c18470d1b624ab2c7eefbc787bc8ae18` and landed tree both resolve to `966ccb5b52ec357d9e1beffa320a3e26370e8ddd`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49862186150) · [Reconcile deferred sweeps](https://github.com/kburson/aitm/actions/runs/49861755861) · [Publish code coverage](https://github.com/kburson/aitm/actions/runs/49861755730) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49860992605) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49860786247) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49860786394) · [Private history](https://github.com/kburson/aitm/actions/runs/49860786266) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49860786484) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49860786161) · [CI](https://github.com/kburson/aitm/actions/runs/49860786330)

Ancillary skipped runs: 49862235893.

GitHub issue closure was observed at 2026-12-16T17:41:52Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1201 | 4924540 | 180018 | 24179 | 638.475 | Unknown | Unknown |
| claude-1201-5c4e61783d6a | 658 | 47618 | 46001 | 338.704 | 0.6505438 | Unknown |
| claude-1201-63b16e15c184 | 658 | 55493 | 48759 | 359.047 | 0.7096237999999999 | Unknown |
| Known subtotal | 4925856 | 283129 | 118939 | 1336.226 | Mixed bases | Unknown |

Partial timing through 2026-12-16T17:41:53.794Z. First worker task 2026-12-16T16:07:18.296Z through merge was 1.4499 elapsed hours. Direct worker and reviewer activity including signoff was 0.3712 agent-hours with 0.3712 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.
