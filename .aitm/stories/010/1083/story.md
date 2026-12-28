---
{
  "blocked-by": [
    1082
  ],
  "blocking": [
    52,
    1084
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1083.json",
    "draft.md",
    "plan/2026-12-08-pr-1087-candidate.json",
    "plan/2026-12-08-pr-1087-hosted.json",
    "plan/2026-12-08-pr-1087-native-final.json",
    "plan/2026-12-08-pr-1087-source.md",
    "plan/2026-12-08-pr-1087-verifier-premerge.json",
    "plan/2026-12-08-pr-1087-verifier-review.json",
    "plan/2026-12-08-spike-execution-jit.json",
    "plan/2026-12-08-spike-execution.md",
    "plan/reviews/2026-12-08-spike-execution-jit-round-1.md",
    "plan/reviews/2026-12-08-spike-execution-jit.md",
    "retro/2026-12-08-1083-agent-cost.md",
    "retro/2026-12-08-1083-delivery.md",
    "retro/2026-12-08-1083-grok-usage.json",
    "retro/2026-12-08-1083-implementer-retrospective.md",
    "retro/2026-12-08-1083-landing.json",
    "retro/2026-12-08-1083-native-completion.json"
  ],
  "id": 1083,
  "issue": "https://github.com/kburson/aitm/issues/1083",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Spike] Qualify admitted verification for Spike deliverables",
  "trips": []
}
---

# [Core Spike] Qualify admitted verification for Spike deliverables

[Issue](https://github.com/kburson/aitm/issues/1083)

## Scope

Capture exact branchless baseline and artifact bytes, prepare through C34, run through C32 admission and the C35 selected lane, and retain durable authenticated evidence. Prove stale binding, changed bytes, and failed execution cannot qualify.

This repair is a prerequisite for [#52](https://github.com/kburson/aitm/issues/52). See the [authorized split](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md) and the [source assessment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/52/plan/2026-12-08-c45-prerequisite-assessment.md). Apply pinned JIT and exact verification and review on the EP18 integration branch.

<details><summary>State history</summary>

```json
[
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

