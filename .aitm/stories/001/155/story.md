---
{
  "blocked-by": [
    154
  ],
  "blocking": [
    156
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 155,
  "issue": "https://github.com/kburson/aitm/issues/155",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T18] Fence authority restore with independent continuity",
  "trips": []
}
---

# [#133 T18] Fence authority restore with independent continuity

[Issue](https://github.com/kburson/aitm/issues/155)

[GitHub issue #155](https://github.com/kburson/aitm/issues/155) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L450)

**Required predecessors** [T17 #154](../154/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T18. Fence authority restore with independent continuity — 3.5h, P1, T17

**Owns** `tools/ci/tia/continuity.py`, `test_tia_continuity.py`.
**Interface** `verify_continuity(local, witness) -> Current | RecoveryHold`
and `record_tail(event, expected_tail) -> ContinuityWitness`.

- [ ] `test_restore_pre_stop_snapshot_with_green_host_stays_held`
  restores old SQLite while a workspace is disconnected and an
  intent unresolved. Verify canonical incident, roster and intent
  survive or ordinary work and merges stay held.
- [ ] Publish the critical ordered event/intent tail with compare-
  and-swap to a separately protected append-only audit ref using a
  distinct trusted identity. Bind the roster and pending mutation
  commitment before emitting an allowance or dispatch. Reconcile
  local/witness disagreement from the retained canonical sequence.
  No receipt or dispatch is issued while the witness is unavailable
  or history is incomplete. V(continuity) passes, including lost
  witness, stale restore and interrupted checkpoint.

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

