# Delivery checklist for #1199

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T12:44:04.957Z **Planning** — Accepted plan 054670dab and specification d09288615 verified. Owner requested isolated worker delivery. Session pickup 2026-12-16T12:42:25.358Z.

## Execution strategy

Use the dependency waves in the accepted plan. Each worker receives a private codex/NUMBER-metrics branch and worktree off verified trunk, then hands off by reviewed PR. No concurrent shared edits. Coordinator owns board transitions, CI, integration, shared validation and the activity ledger. External reviewers have separate read-only assignments. Gate #523 on all twelve verified deliveries and real qualification.

After scope review retain 43.5 implementation agent-hours as the initial forecast, excluding coordination, review and external waits. Refine each assignment before dispatch. Customer clock starts at the session pickup above. Interval evidence is partial during bootstrap. Count distinct workers additively, count the coordinator once and exclude passive waits. Keep board and acknowledgment endpoints separate.
- 2026-12-16T12:44:32.533Z **Dev** — Ordinary native admission clear. Primary target trunk at 0b66a462ae215f620148d3623d87ef32c203718f. Release #1200 only.

[Live activity and coverage](activity.md)

- 2026-12-16T16:06:26.104Z · [#1200 delivered](../../../012/1200/retro/delivery.md) via [PR #1212](https://github.com/kburson/aitm/pull/1212).

### Parallel wave after #1200

Codex worker-1201 and worker-1202 started in separate worktrees at trunk 8d3c1f322. The first owns Core interval reduction and the second owns Usage adapters, journal and its test inventory. The coordinator owns a cross-package byte check. Integrate each child through a separate PR, refreshing the second against the new base as necessary. Use neutral commit subjects to avoid early closure.

The workers agreed on pickup, channel_ack, handoff_ack, reopen and approval_grant. Pair start and end records using Fact.operation within story and cycle, and link causes by Fact.event. Host authority and terminal coverage remain explicit inputs.

#1207 handoff from [#1202 review](../../../012/1202/plan/reviews/claude-e9e80e53b168.md). Require deterministic operation identity per delivery generation and lookup before retries. Test a timeout followed by an attempted new operation. Keep only sanitized conflict evidence. Use dedicated private journal storage, independently authorized final checkpoints and fail closed on missing producer coverage or conflicting heads. Check post-ack activity in reduction.

- 2026-12-16T17:18:25.899Z · [#1202 delivered](../../../012/1202/retro/delivery.md) via [PR #1218](https://github.com/kburson/aitm/pull/1218).

#1205 and #1207 handoff from [#1201 review](../../../012/1201/plan/reviews/claude-63b16e15c184.md). Carry unallocated_shared to affected child effort even when the child has independent clocks and engagement. Require designated endpoint receipts and authenticated producer inventory. Supply timing gaps for incomplete pause coverage.

- 2026-12-16T17:41:57.520Z · [#1201 delivered](../../../012/1201/retro/delivery.md) via [PR #1217](https://github.com/kburson/aitm/pull/1217).

- 2026-12-16T17:59:26.782Z · [#1203 delivered](../../../012/1203/retro/delivery.md) via [PR #1219](https://github.com/kburson/aitm/pull/1219).

- 2026-12-16T18:41:08.496Z · [#1205 delivered](../../../012/1205/retro/delivery.md) via [PR #1221](https://github.com/kburson/aitm/pull/1221).

- 2026-12-16T18:53:11Z **Paused** at the #1204 review spending limit. No further review or work pending owner direction. Preserve the open #1206 branch and all evidence. Resume with a separately recorded interval.

- 2026-12-16T19:19:11.429Z **Resumed** by owner authorization for one additional independent Claude review of #1204 following correction and fresh CI. The coordinator task gap from 18:53:41.408Z to 19:19:11.429Z was 1,530.021 s. Preserve gross calendar and exclude this interval from coordinator engagement. No verified production approval deduction claimed.

- 2026-12-16T19:44:10.042Z · [#1204 delivered](../../../012/1204/retro/delivery.md) via [PR #1220](https://github.com/kburson/aitm/pull/1220).

- 2026-12-16T20:10:10.250Z · [#1206 delivered](../../../012/1206/retro/delivery.md) via [PR #1222](https://github.com/kburson/aitm/pull/1222).

## Recurring validation failure

The Usage test test_native_inventory_rejects_raced_membership_and_replaced_inode reported Metadata inventory file changed during hosted checks on [#1203](https://github.com/kburson/aitm/actions/runs/49860921112/job/153645173348), [#1204](https://github.com/kburson/aitm/actions/runs/49883668871/job/153725726945) and [#1207](https://github.com/kburson/aitm/actions/runs/49902744150/job/153794056491). All three passed isolated reruns. Preserve the failure evidence for a separate Usage investigation. Do not classify unattended CI time as agent effort.

- 2026-12-16T21:20:31.242Z · [#1207 delivered](../../../012/1207/retro/delivery.md) via [PR #1223](https://github.com/kburson/aitm/pull/1223).

- #1208, #1209 and #1211 launched from dff49a53e after #1207 delivery. The isolated adapter checks do not supply proof of a live channel. Live qualification requires prior binding of independent authority, observer, receipt lookup and scope.

- 2026-12-16T22:06:03.057Z · [#1208 delivered](../../../012/1208/retro/delivery.md) via [PR #1224](https://github.com/kburson/aitm/pull/1224).

- 2026-12-16T22:24:03.261Z · [#1209 delivered](../../../012/1209/retro/delivery.md) via [PR #1225](https://github.com/kburson/aitm/pull/1225).

- 2026-12-16T22:42:12.253Z · [#1211 delivered](../../../012/1211/retro/delivery.md) via [PR #1226](https://github.com/kburson/aitm/pull/1226).

- 2026-12-16T23:03:32.291Z · [#1210 source delivered, qualification held](../../../012/1210/retro/delivery.md) via [PR #1227](https://github.com/kburson/aitm/pull/1227).
- 2026-12-17T18:03:17.207Z **Done** · Private suite PASS on three independently signed deliveries and all five controls. All 76 comparisons matched. See #1210 plan/live.md. Signed off by coordinator. No live publication or estimator activation.

## Project 24 reconciliation

[Readback for all 13 rows](housekeeping.md). Verified native PR links, Actual, Partial coverage, issue body calculations, Closed and Done. The epic body includes the two references above the manual limit.
