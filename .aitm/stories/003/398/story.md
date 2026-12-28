---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/370-native-engagement-backfill-20261119-398.json",
    "plan/2026-11-19-398-independent-refinement.md",
    "plan/2026-11-19-398-production-boundary-refine.md"
  ],
  "id": 398,
  "issue": "https://github.com/kburson/aitm/issues/398",
  "kind": "story",
  "origin": ".aitm/stories/003/370/plan/2026-11-19-370-suite-level-selection.md",
  "parent": 370,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Qualify suite selection for a bounded production change on hosted Ubuntu",
  "trips": []
}
---

# Qualify suite selection for a bounded production change on hosted Ubuntu

[Issue](https://github.com/kburson/aitm/issues/398)

[GitHub issue #398](https://github.com/kburson/aitm/issues/398) · [Parent #370](../370/story.md) · [Suite-level plan](../370/plan/2026-11-19-370-suite-level-selection.md).

Qualify suite-level selection for one real, bounded production-code change on hosted Ubuntu. Build on [#393's Grok ingestion and replay qualification](https://github.com/kburson/aitm/issues/393) and reuse [#383's exact Git snapshot resolver](https://github.com/kburson/aitm/issues/383). Use the existing Grok replay pytest suite first. Audit the private headless token decoder in `packages/aitm-usage/src/aitm_usage/sources/grok.py` as a candidate. Its containing adapter is shared, so qualification depends on establishing the specific changed behavior's reach. If the proposed input cannot be bounded, record the fallback and choose another demonstrably bounded production input.

## Acceptance

- Declare the runnable pytest target, the versioned production-input boundary, and the expected cases before execution. Trace the production path through its callers, callback or argument flow, fixtures, and downstream consumers, including any subprocess use. Explain what binds the change to the target suite and how shared or ambiguous consumers cause a full assignment.
- Bind each case to the literal PR base, head, GitHub-tested merge commit and tree, verify ordered parents, and recheck the exact snapshots. Exercise a positive production-code edit, a seeded behavior regression in the same boundary, and a related shared or out-of-boundary edit that falls back to full. Invalid or drifted identity and incomplete test evidence must hold the result.
- Compare the declared suite assignment, current path-map decision, and full-suite outcomes on the same tested tree and comparable hosted Ubuntu runner for each case. Retain exact pytest IDs, per-test outcomes, setup, selection and execution times, and total measured lane time. Demonstrate a useful total-time saving on the positive production change and zero missed failures or mismatched selected outcomes in the declared cases.
- Record the evidence and disposition under [#370](https://github.com/kburson/aitm/issues/370). Keep the experiment advisory and isolated. Preserve the required workflow, path map, evaluator, verifier, branch rules, and pinned #355 command.

[#393 qualification and scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/370/plan/2026-11-19-370-grok-suite-shadow-findings.md)

## Bounded production qualification

The [#398 shadow findings](../370/plan/2026-11-19-370-bounded-production-shadow-findings.md) record a pass for the declared decoder change. Both assigned and full runs caught the seeded failure. The related shared edit selected full. The required gate retains its current role.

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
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

