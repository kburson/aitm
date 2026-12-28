---
{
  "blocked-by": [
    157,
    158
  ],
  "blocking": [
    161
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-159.json"
  ],
  "id": 159,
  "issue": "https://github.com/kburson/aitm/issues/159",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T22] Implement conditional merge and reconciliation",
  "trips": []
}
---

# [#133 T22] Implement conditional merge and reconciliation

[Issue](https://github.com/kburson/aitm/issues/159)

[GitHub issue #159](https://github.com/kburson/aitm/issues/159) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L528)

**Required predecessors** [T20 #157](../157/story.md), [T21 #158](../158/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T22. Implement conditional merge and reconciliation — 4h, P1, T20/T21

**Owns** `tools/ci/tia/merge.py`, `test_tia_merge.py`.
**Interface** `authorize_merge(request, incident, full_or_pr_proof) -> Intent`
and `reconcile(intent, provider_readback) -> MergeResult`.

- [ ] `test_head_or_base_moved_at_mutation_refuses`,
  `test_stop_between_intent_and_dispatch_and_during_uncertain_merge`, and
  `test_timeout_reconciles_without_duplicate_merge` assert exactness.
- [ ] Apply only T21's qualified method. Validate review, protection,
  base/head, tree, incident version and actor separation. Serialize
  reservation, final admission and dispatch with stop recording. Use
  T20's live continuity gate and admit only the bound exact repair in
  the current version. Test that an unauthorized or second full-pass
  candidate is refused. Cancel
  unsent stale intents. Keep an in-flight unknown intent and the stop
  fence durable. Admit no subsequent merge while ordering remains
  unknown. A conclusively earlier host commit becomes incident
  baseline evidence. Hold on
  drift or unexpected tree. V(merge) and the disposable host
  replay pass before any use as authority.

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

