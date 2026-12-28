---
{
  "blocked-by": [
    154
  ],
  "blocking": [
    165
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 164,
  "issue": "https://github.com/kburson/aitm/issues/164",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T27] Enroll workspaces and issue bounded decisions",
  "trips": []
}
---

# [#133 T27] Enroll workspaces and issue bounded decisions

[Issue](https://github.com/kburson/aitm/issues/164)

[GitHub issue #164](https://github.com/kburson/aitm/issues/164) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L611)

**Required predecessors** [T17 #154](../154/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T27. Enroll workspaces and issue bounded decisions — 4h, P1, T17

**Owns** `tools/ci/tia/workspaces.py`, `test_tia_workspaces.py`.
**Interface** `enroll(identity, generation) -> Workspace` and
`admit(workspace, operation, now) -> Lease | Denial`.

- [ ] `test_disconnect_or_withdrawal_retains_roster_obligation` and
  `test_expired_or_wrong_generation_lease_refuses` exercise identity
  reuse, late enrollment and a disconnected runner.
- [ ] Snapshot the roster at stop. Allow only scoped diagnosis,
  repair, review, and later update under the appropriate phase.
  Proposed bound is a fresh decision per mutation batch with a
  60-second maximum lease and an earlier safe interruption point
  where supported. V(workspaces) passes. Unavailable authority
  refuses fresh ordinary mutations. T27 tests a local decision
  function only. T33 calls it in the live entry point after T20's
  current continuity proof and T32's applicable fix check.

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

