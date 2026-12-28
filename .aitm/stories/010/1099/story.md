---
{
  "blocked-by": [
    1098
  ],
  "blocking": [
    57,
    1100
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1099.json",
    "draft.md",
    "plan/2026-12-08-pr-1107-hosted.json",
    "plan/2026-12-08-pr-1107-native-final.json",
    "plan/2026-12-08-pr-1107-source.md",
    "plan/2026-12-08-pr-1107-verifier-premerge.json",
    "plan/2026-12-08-pr-1107-verifier-review.json",
    "plan/2026-12-08-recovery-execution-jit.json",
    "plan/2026-12-08-recovery-execution.md",
    "plan/reviews/2026-12-08-recovery-execution-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-execution-jit-round-2.md",
    "plan/reviews/2026-12-08-recovery-execution-jit.md",
    "plan/reviews/2026-12-09-pr-1107-local-verification.md",
    "plan/reviews/2026-12-09-pr-1107-native-proof-index.json",
    "retro/2026-12-08-1099-agent-cost.md",
    "retro/2026-12-08-1099-delivery.md",
    "retro/2026-12-08-1099-grok-usage.json",
    "retro/2026-12-08-1099-implementer-retrospective.md",
    "retro/2026-12-08-1099-landing.json",
    "retro/2026-12-08-1099-native-completion.json"
  ],
  "id": 1099,
  "issue": "https://github.com/kburson/aitm/issues/1099",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Execute managed verification under evidence-only custody",
  "trips": []
}
---

# [Core Recovery] Execute managed verification under evidence-only custody

[Issue](https://github.com/kburson/aitm/issues/1099)

Admit one exact ordinary recovery subject through installed managed preparation and verification, retain the actual typed effect and receipt, and qualify current and historical recovery proof. Reuse the managed runner and keep ordinary and Spike execution boundaries.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3 agent-hours**, size S, P1. Ready-for-plan leaf estimate. JIT replaces it if the accepted plan will not fit in four hours. This figure is an estimate, not measured actual time.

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

