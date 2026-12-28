---
{
  "blocked-by": [
    23,
    55,
    56,
    59,
    60,
    61,
    62,
    65,
    66,
    67,
    240,
    691,
    831,
    1104
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-10-broader-feasibility.json",
    "plan/2026-12-10-broader-feasibility.md",
    "plan/2026-12-10-feasibility.json",
    "plan/2026-12-10-feasibility.md",
    "plan/2026-12-10-standalone-delivery-plan.md",
    "plan/2026-12-10-standalone-interleaved.json",
    "plan/2026-12-10-standalone-spike-data.json",
    "plan/2026-12-10-worker-fallback.md",
    "plan/2026-12-14-delivery.md",
    "plan/2026-12-14-git-timing/README.md",
    "plan/2026-12-14-git-timing/adapter-internal.csv",
    "plan/2026-12-14-git-timing/adapter-trace.csv",
    "plan/2026-12-14-git-timing/adapters.csv",
    "plan/2026-12-14-git-timing/commands.csv",
    "plan/2026-12-14-git-timing/diagnostics.csv",
    "plan/2026-12-14-git-timing/environment.json",
    "plan/2026-12-14-git-timing/launch.csv",
    "plan/2026-12-14-git-timing/method.md",
    "plan/2026-12-14-git-timing/reads.csv",
    "plan/2026-12-14-git-timing/scale.csv",
    "plan/2026-12-14-git-timing/sequence.csv",
    "plan/2026-12-14-git-timing/validation.csv",
    "plan/2026-12-14-installed-checkpoint.json",
    "plan/2026-12-14-installed-checkpoint.md",
    "plan/2026-12-14-jit-review.md",
    "plan/reviews/2026-12-10-broader-feasibility-review.md",
    "plan/reviews/2026-12-10-feasibility-jit.md",
    "plan/reviews/2026-12-10-standalone-spike-plan-review.md",
    "retro/checks.md",
    "retro/delivery.md",
    "retro/initial.json",
    "retro/installed.json",
    "retro/paired.json",
    "retro/reverified.json",
    "retro/reviews.md"
  ],
  "id": 1146,
  "issue": "https://github.com/kburson/aitm/issues/1146",
  "kind": "story",
  "origin": ".aitm/stories/004/491/plan/2026-12-10-performance-replan-draft.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Reduce installed Core read latency",
  "trips": []
}
---

# [Core] Reduce installed Core read latency

[Issue](https://github.com/kburson/aitm/issues/1146)

Originating epic #491. This completed follow-up had its own timing design and does not gate Core M1. Historic estimate four implementation agent-hours, P1/S.

Reduce installed read latency while preserving the pinned tree, committed policy, full guard explanation, and failure semantics. The [measured acceptance plan](plan/2026-12-14-delivery.md) supersedes the 135 ms checkpoint. [Independent plan review](plan/2026-12-14-jit-review.md) passed. M1 gates remain unchanged.

[Linked PR #1174](https://github.com/kburson/aitm/pull/1174) · [Test evidence](retro/checks.md)

## Delivery of #1146

[Linked PR #1174](https://github.com/kburson/aitm/pull/1174) merged into [trunk](https://github.com/kburson/aitm/commit/d3789a0a23ba729de14f7761ed89bbbd68b1a4e6). The merge tree matches the reviewed and tested tree dcd74b9c511acefffe08f086451c26ff9743c60e. Core M1 gates remain unchanged. No release was published or installed over the existing private version.

The owner replaced the standalone 135 ms checkpoint with measured per-command expectations. Both binding criteria passed for each command. The candidate missed the four aspirational target medians in the acceptance run. The subsequent paired comparison was faster in 79 of 80 pairs. Median reductions were 18.2% for show, 18.8% for list, 26.7% for backlog explain and 31.4% for bound development explain. These measurements apply to the reference machine and fixtures.

[Acceptance plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1146/plan/2026-12-14-delivery.md) · [Measurements and CI](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1146/retro/checks.md) · [Independent reviews](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1146/retro/reviews.md) · [Trusted verification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/011/1146/retro/reverified.json)

## Agent Cost

| Agent and scope | Cached input tokens | New input tokens | Output tokens | Verified billed USD |
| --- | ---: | ---: | ---: | --- |
| Codex · spikes, implementation and delivery | Unknown | Unknown | Unknown | Unknown |
| Grok · feasibility and plan reviews | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 Build Fast · SAR | 845,824 | 72,973 | 18,827 | Unknown |
| Grok 4.7 Build Fast · XPR | 0 | 39,267 | 9,268 | Unknown |
| Known review subtotal | 845,824 | 112,240 | 28,095 | Unknown |

Reviewer usage reported $0.46363760 and $0.09121656 respectively. Verified billing and full story totals are unknown.

## Post-merge checks

- [Publish code coverage (workflow_run)](https://github.com/kburson/aitm/actions/runs/49439587819) passed
- [Sync Blocked-By (issues)](https://github.com/kburson/aitm/actions/runs/49439178346) passed
- [Sync Blocked-By (repository_dispatch)](https://github.com/kburson/aitm/actions/runs/49439179109) passed
- [Private TIA (push)](https://github.com/kburson/aitm/actions/runs/49439175948) passed
- [Private viewer (push)](https://github.com/kburson/aitm/actions/runs/49439175799) passed
- [CI (push)](https://github.com/kburson/aitm/actions/runs/49439175911) passed

## Historical evidence

[Historical optimization amendment](../../004/491/plan/2026-12-10-performance-replan-draft.md) · [Pickup draft](../../004/491/plan/2026-12-10-read-path-pickup-draft.md)

The [feasibility checkpoint failed](plan/2026-12-10-feasibility.md). The best installed samples were 369 ms for `show`, 366 ms for `list`, and 554 ms for `explain`. Carry the measured gap into the [EP22 replan](../../004/491/plan/2026-12-10-read-path-replan.md) before Develop.

The [owner-approved broader feasibility run](plan/2026-12-10-broader-feasibility.md) cut native Git starts to six per read. All standalone fresh CLI candidates still exceeded 150 ms. An experimental warmed worker reduced median client wall time but introduced readiness, cold-start, and latency-tail questions. The story remains in Planning.

The [standalone spike and delivery plan](plan/2026-12-10-standalone-delivery-plan.md) records the narrower warm-index path, remaining explanation startup work, and the exact checkpoint for resuming Develop. All disposable spike tests and prototypes were removed. Planning retains measurements and the implementation order.

[Owner decision and Core M1 scope](../../004/491/plan/2026-12-10-approved-measured-read-gate.md)

The [December 14 installed checkpoint](plan/2026-12-14-installed-checkpoint.md) improved median show, list and bound explain by 18.2%, 13.7% and 29.3%. Every sample still exceeded 135 ms. Retain Planning pending a new approach or an explicit change to the standalone acceptance target. [Raw observations](plan/2026-12-14-installed-checkpoint.json).

The [Git timing spike](plan/2026-12-14-git-timing/README.md) measured 11 native scenarios, seven write sizes and four installed read paths on both builds. Trunk median Git wait was 184 ms for show, 188 ms for list, 342 ms for backlog explain and 797 ms for bound explain. Use the [measured subsystem expectations](plan/2026-12-14-git-timing/reads.csv) and [adapter timings](plan/2026-12-14-git-timing/adapters.csv) for investigation on the reference machine. The existing standalone checkpoint and release gates remain unchanged.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

