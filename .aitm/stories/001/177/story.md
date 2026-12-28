---
{
  "blocked-by": [
    174,
    175
  ],
  "blocking": [
    178
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 177,
  "issue": "https://github.com/kburson/aitm/issues/177",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T40] Rehearse exact repair of a merge-only hold",
  "trips": []
}
---

# [#133 T40] Rehearse exact repair of a merge-only hold

[Issue](https://github.com/kburson/aitm/issues/177)

[GitHub issue #177](https://github.com/kburson/aitm/issues/177) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L823)

**Required predecessors** [T37 #174](../174/story.md), [T38 #175](../175/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T40. Rehearse exact repair of a merge-only hold — 3.5h, P1, T37/T38

**Owns** the isolated broken-scheduled-setup repair and release trace.
**Interface** bound merge-only recovery proof for T41.

- [ ] Use T37's broken scheduled setup, with no verified failing test.
  Record the appointed owner's substantiation of the trunk control
  cause. Bind the single exact repair PR to the current hold version,
  with independent gate-change disposition.
- [ ] Require T24's full candidate proof and T22's conditional host
  mutation. Run a fresh full suite on confirmed current trunk. Retain
  refusal while another recorded cause is unresolved, then the
  verified merge-only release with no workspace-update phase.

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

