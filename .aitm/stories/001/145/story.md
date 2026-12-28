---
{
  "blocked-by": [
    144
  ],
  "blocking": [
    146
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 145,
  "issue": "https://github.com/kburson/aitm/issues/145",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T08] Implement qualified complete collection",
  "trips": []
}
---

# [#133 T08] Implement qualified complete collection

[Issue](https://github.com/kburson/aitm/issues/145)

[GitHub issue #145](https://github.com/kburson/aitm/issues/145) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L291)

**Required predecessors** [T07 #144](../144/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T08. Implement qualified complete collection — 4h, P1, T07

**Owns** `tools/ci/tia/collect.py`, `test_tia_collect.py` and the
qualified T07 collection adapter.
**Interface** `collect(candidate, control_identity, runner_identity) -> CollectionProof`.

- [ ] `test_new_candidate_id_cannot_be_hidden_before_assignment`
  exercises deletion of a newly discovered case even when the base
  inventory still matches. Reject when completeness is unprovable.
- [ ] Establish the complete collection before creating assignments.
  Use T07's isolated mechanism. Bind exact candidate, qualified
  observer, controls and platform. V(collect) and the hosted attack
  fixture pass independently of how many IDs later execute.

## Terminal disposition

Discarded as not planned without a qualification result. [Replan](../133/plan/2026-11-12-133-advisory-and-qualification-replan.md) · [Native closure receipt](../133/plan/2026-11-12-133-advisory-and-qualification-readback.json).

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

