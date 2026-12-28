---
{
  "blocked-by": [
    142,
    150
  ],
  "blocking": [
    171
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 151,
  "issue": "https://github.com/kburson/aitm/issues/151",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T14] Run the full and TIA shadow workflow",
  "trips": []
}
---

# [#133 T14] Run the full and TIA shadow workflow

[Issue](https://github.com/kburson/aitm/issues/151)

[GitHub issue #151](https://github.com/kburson/aitm/issues/151) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L380)

**Required predecessors** [T05 #142](../142/story.md), [T13 #150](../150/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T14. Run the full and TIA shadow workflow — 4h, P1, T05/T13

**Owns** `.github/workflows/tia-shadow.yml`,
`tools/ci/tia/hosted.py`, `test_tia_hosted.py`.
**Interface** `shadow(candidate, policy) -> AdvisoryReport`.

- [ ] `test_shadow_cannot_publish_merge_authority` and
  `test_sharded_comparison_requires_identical_candidate` assert
  equal serial/shard node, outcome, line/branch and child proof.
- [ ] Expose package/lane/shard as separate hosted jobs. Keep #103
  as required, publish read-only summaries and exact witness paths.
  Derive hosted assignments only from qualified collection. Force
  full on T10 gate changes and show unresolved approvals hold.
  V(hosted) and an isolated hosted serial versus sharded run pass.
  Do not move the required gate in this story.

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

