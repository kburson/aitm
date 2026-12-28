---
{
  "blocked-by": [
    162,
    170,
    171
  ],
  "blocking": [
    177
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 174,
  "issue": "https://github.com/kburson/aitm/issues/174",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T37] Rehearse merge-only holds",
  "trips": []
}
---

# [#133 T37] Rehearse merge-only holds

[Issue](https://github.com/kburson/aitm/issues/174)

[GitHub issue #174](https://github.com/kburson/aitm/issues/174) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L775)

**Required predecessors** [T25 #162](../162/story.md), [T33 #170](../170/story.md), [T34 #171](../171/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T37. Rehearse merge-only holds — 4h, P1, T25/T33/T34

**Owns** isolated coverage, skip and unavailable-evidence fixtures
and their separate receipts.
**Interface** verified merge-only hold results for T41.

- [ ] After passing selected validation in the isolated fixture,
  observe scheduled coverage-floor miss and, in a distinct run,
  an undisposed skip of an unselected test. For each, retain
  denied ordinary merge and fresh allowed ordinary work.
- [ ] Inject broken scheduled setup with no outcomes and retain
  evidence of the merge hold and permitted work. Neither a missing
  report nor a skipped case can impersonate a verified failing test.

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

