---
{
  "blocked-by": [
    152
  ],
  "blocking": [
    154
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 153,
  "issue": "https://github.com/kburson/aitm/issues/153",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T16] Define the line incident reducer",
  "trips": []
}
---

# [#133 T16] Define the line incident reducer

[Issue](https://github.com/kburson/aitm/issues/153)

[GitHub issue #153](https://github.com/kburson/aitm/issues/153) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L413)

**Required predecessors** [T15 #152](../152/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T16. Define the line incident reducer — 3.5h, P1, T15

**Owns** `tools/ci/tia/incident.py`, `test_tia_incident.py`.
**Interface** `reduce_incident(state, event) -> Incident` with typed owner appointment,
repair-candidate binding and external-cause disposition.

- [ ] `test_pr_failure_is_local`, `test_second_failure_advances_stop_version`,
  and `test_verified_skip_or_floor_miss_holds_merges_only` distinguish
  false, missing and complete outcomes.
- [ ] Fold ordered facts idempotently, with verified test failure
  taking precedence over merge-only holds. Version distinct unresolved
  causes and fence stale repair, recovery and workspace evidence.
  Persist the appointed owner and exactly one eligible repair PR
  identity, head, base, tree and incident version. Bind a source
  repair under a merge-only hold only after that owner substantiates
  the trunk-source/control cause. Reject unauthorized appointments,
  old assignments and a second full-passing PR.
  V(incident) passes for late pass, duplicate and wrong repository.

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

