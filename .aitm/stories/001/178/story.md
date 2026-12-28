---
{
  "blocked-by": [
    172,
    176,
    177
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 178,
  "issue": "https://github.com/kburson/aitm/issues/178",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T41] Rehearse rollback with a live stop",
  "trips": []
}
---

# [#133 T41] Rehearse rollback with a live stop

[Issue](https://github.com/kburson/aitm/issues/178)

[GitHub issue #178](https://github.com/kburson/aitm/issues/178) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L837)

**Required predecessors** [T35 #172](../172/story.md), [T39 #176](../176/story.md), [T40 #177](../177/story.md).

The planning estimate is 3 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T41. Rehearse rollback with a live stop — 3h, P1, T35/T39/T40

**Owns** `tools/ci/tia/rollback.py`, `test_tia_rollback.py` and the
disposable rollback report.
**Interface** `change_validation_mode(mode, incident, proof) -> Decision`.

- [ ] `test_full_fallback_preserves_live_stop_and_roster` switches
  simulated selected validation to full with a verified test stop
  and an outstanding workspace receipt. Prove the stop persists,
  ordinary merges and work remain fenced, and the roster is intact.
- [ ] Exercise the policy transition in the isolated rehearsal.
  Restoring selected validation requires fresh control qualification
  and separate authorization. V(rollback) and the bound trace pass.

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

