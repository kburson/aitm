---
{
  "blocked-by": [
    186
  ],
  "blocking": [
    188
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.75,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "M",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/native-e326ae24af6dccecdde2a46e-187.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-r3.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/jit-review-v1.md",
    "plan/reviews/jit-review-v2.md",
    "plan/reviews/jit-v1.md",
    "plan/reviews/jit-v2.md",
    "retro/2026-11-10-timing-attribution.md"
  ],
  "id": 187,
  "issue": "https://github.com/kburson/aitm/issues/187",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A02] Resolve timing attribution and the legacy seed",
  "trips": []
}
---

# [#181 A02] Resolve timing attribution and the legacy seed

[Issue](https://github.com/kburson/aitm/issues/187)

[GitHub issue #187](https://github.com/kburson/aitm/issues/187) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L64)

Required predecessors #186. The proposed estimate is 3.75 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A02. Resolve timing attribution and the legacy seed

- [ ] Test `test_stable_observation_and_seed_overlap`. Replaying identical scope and payload counts once. Two scopes or roles for one observation hold both assignments. Two different keys for the same actor concurrently attributed to different child stories hold the overlapping span in both. Nonoverlapping portions remain eligible with partial coverage. Potential legacy overlap without correspondence stays unresolved. The registered #181 v0 seed has ten story rows with typed phase, role and attempt Unknown; unregistered or digest-mismatched copies add nothing.
- [ ] Run red. Implement `resolve_timing` using stable identity independent of mutable attribution. Resolve one direct assignment per observation. Detect overlapping same-actor contributions across direct stories before the metric fold, including distinct observation keys. Hold each unresolved overlap, retaining unaffected spans and a gap for every implicated scope. Distinguish replay, conflict, unsupported and missing evidence. Treat the v0 receipt at the accepted digest as the only multi-story legacy seed. Take direct intervals from it; its rollup numbers are readback checks.
- [ ] Run green and retain tests that demonstrate double-count prevention and recovery boundaries. Proven production split/reassignment and migration use the C qualification checkpoint.

## Delivery evidence

[Accepted design, plan and JIT](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

[Source PR #208](https://github.com/kburson/aitm/pull/208) · [Signed hosted verification](plan/hosted-verification-r3.json) · [Independent review](plan/post-ci-source-review.md) · [Implementer sign-off](retro/2026-11-10-timing-attribution.md).

Verified on trunk at `e4701f2e89d34f93f13d717199254b66aa3f0457`. GitHub is Closed as Completed and the AITM-PY item is Done. #188's A02 prerequisite is delivered.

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
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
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
{
  "refine": {
    "agent_hours": 3.75,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "M",
    "source": null
  }
}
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

