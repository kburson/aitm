---
{
  "blocked-by": [
    149
  ],
  "blocking": [
    151,
    152
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 150,
  "issue": "https://github.com/kburson/aitm/issues/150",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T13] Combine coverage and timing",
  "trips": []
}
---

# [#133 T13] Combine coverage and timing

[Issue](https://github.com/kburson/aitm/issues/150)

[GitHub issue #150](https://github.com/kburson/aitm/issues/150) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L366)

**Required predecessors** [T12 #149](../149/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T13. Combine coverage and timing — 3.5h, P1, T12

**Owns** `tools/ci/tia/aggregate.py`, `test_tia_aggregate.py`.
**Interface** `aggregate(results, coverage, spans) -> GateReport`.

- [ ] `test_coverage_union_preserves_line_branch_and_child` rejects
  a wrong-tree child receipt and distinguishes 89.5% from 90%.
  `test_elapsed_envelope_is_not_sum` tests overlapping shards.
- [ ] Reuse #103 product/helper and wheel checks with exact compatible
  source and the unrounded 90% floor per active product package. Keep
  all three elapsed envelopes and separate queue,
  setup, execution and collector spans. V(aggregate) passes against
  the baseline and deliberately mismatched coverage.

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

