---
{
  "blocked-by": [
    146,
    163,
    165
  ],
  "blocking": [
    169
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 168,
  "issue": "https://github.com/kburson/aitm/issues/168",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T31] Produce trusted workspace update observations",
  "trips": []
}
---

# [#133 T31] Produce trusted workspace update observations

[Issue](https://github.com/kburson/aitm/issues/168)

[GitHub issue #168](https://github.com/kburson/aitm/issues/168) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L675)

**Required predecessors** [T09 #146](../146/story.md), [T26 #163](../163/story.md), [T28 #165](../165/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T31. Produce trusted workspace update observations — 4h, P1, T09/T26/T28

**Owns** `tools/ci/tia/workspace_observe.py`,
`test_tia_workspace_observe.py`.
**Interface** `observe_workspace(challenge, workspace, probe) -> WorkspaceReceipt`.

- [ ] `test_forged_or_replayed_fix_claim_is_denied` binds a fresh
  authority challenge, identity, generation, incident, repaired
  base, effective working-state digest and incident regression result.
- [ ] Measure tracked and relevant local changes and run the
  current T26 authority-bound probe through the qualified
  observation route. Refuse a stale or client-supplied probe or
  observation, and rebind on an incident version change. Qualify a real
  enrolled workspace, including an effective-state change during
  measurement. V(workspace_observe) and the native proof pass.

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

