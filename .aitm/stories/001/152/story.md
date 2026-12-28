---
{
  "blocked-by": [
    150
  ],
  "blocking": [
    153,
    160
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 152,
  "issue": "https://github.com/kburson/aitm/issues/152",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T15] Schedule full trunk validation and ingest evidence",
  "trips": []
}
---

# [#133 T15] Schedule full trunk validation and ingest evidence

[Issue](https://github.com/kburson/aitm/issues/152)

[GitHub issue #152](https://github.com/kburson/aitm/issues/152) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L396)

**Required predecessors** [T13 #150](../150/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T15. Schedule full trunk validation and ingest evidence — 3.5h, P1, T13

**Owns** `.github/workflows/tia-full.yml`,
`tools/ci/tia/scheduled.py`, `test_tia_scheduled.py`.
**Interface** `ingest(run, trusted_expectation, now) -> HealthEvent`.

- [ ] `test_failed_test_precedes_incomplete_run` and
  `test_overdue_schedule_holds_merges` authenticate negative evidence
  independently of final success. Unknown is never healthy.
- [ ] Use nightly full validation in the isolated target, with an
  immediate incident-bound dispatch for recovery. Proposed default
  freshness is 30 hours since the last qualifying completion,
  with missed-dispatch detection independent of that workflow.
  Reconcile all outcomes against the last trusted full trunk baseline
  using T10's ordered intervening inventory dispositions.
  V(scheduled) and a hosted skipped/missing shard drill pass.

## Superseded scope hold

Keep this original scope on hold under the [reviewed #133 fallback](https://github.com/kburson/aitm/blob/62b2c5f5af388a1b889c8440d91bc89a365effbd/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md). The native dependencies remain historical.

## Replaced scope

On 2026-11-16 the owner replaced this unfinished scope. The record and any evidence stay. [Replacement](../133/plan/2026-11-16-133-pr-feedback-replacement.md).

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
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

