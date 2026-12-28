---
{
  "blocked-by": [
    173
  ],
  "blocking": [
    176,
    177
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 175,
  "issue": "https://github.com/kburson/aitm/issues/175",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T38] Rehearse conditional repair and fresh trunk proof",
  "trips": []
}
---

# [#133 T38] Rehearse conditional repair and fresh trunk proof

[Issue](https://github.com/kburson/aitm/issues/175)

[GitHub issue #175](https://github.com/kburson/aitm/issues/175) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L789)

**Required predecessors** [T36 #173](../173/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T38. Rehearse conditional repair and fresh trunk proof — 4h, P1, T36

**Owns** disposable broken-base repair fixture and bound host trace.
**Interface** incident, admitted exact repair, actual host outcome
and current-trunk full proof for T39.

- [ ] Reuse T23's qualified broken-base fixture. Require full pass
  on the exact combined repair candidate. Reconcile an ambiguous
  mutation and replay the conditional head/base race fixtures from
  T21. A partial repair and an unapproved resulting tree are refused.
- [ ] Run the full suite on the confirmed current trunk. Retain
  the verified transition to workspace update, with ordinary
  merges and code work still stopped for the test incident.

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

