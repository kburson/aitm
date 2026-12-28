---
{
  "blocked-by": [
    162,
    167,
    168
  ],
  "blocking": [
    170
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 169,
  "issue": "https://github.com/kburson/aitm/issues/169",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T32] Verify workspace updates and release barrier",
  "trips": []
}
---

# [#133 T32] Verify workspace updates and release barrier

[Issue](https://github.com/kburson/aitm/issues/169)

[GitHub issue #169](https://github.com/kburson/aitm/issues/169) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L691)

**Required predecessors** [T25 #162](../162/story.md), [T30 #167](../167/story.md), [T31 #168](../168/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T32. Verify workspace updates and release barrier — 4h, P1, T25/T30/T31

**Owns** `tools/ci/tia/restart.py`, `test_tia_restart.py`.
**Interface** `acknowledge(incident, effective_snapshot, fix_proof) -> WorkspaceReceipt`
and `release(incident, current_receipts) -> Decision`. Export
`check_effective(workspace, fresh_receipt, incident) -> Current | Hold`
for T33 to call before live lease issuance.

- [ ] `test_repaired_ancestry_with_bad_conflict_stays_held` and
  `test_final_workspace_receipt_reopens_only_current_stop` verify
  relevant working changes, disconnected workspace, and new failure
  between update and release.
- [ ] Use the incident regression probe on effective state as well
  as ancestry. Verify the T26 probe version and digest, bind workspace
  and generation, and recheck every
  current receipt before release and at next admission. Preserve
  user changes and never clear the roster by enrollment withdrawal.
  Consume the challenged receipt from T31 and re-observe effective
  state at release and next admission. A change after acknowledgment
  invalidates eligibility until the new proof verifies.
  V(restart) passes.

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

