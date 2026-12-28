---
{
  "blocked-by": [
    65
  ],
  "blocking": [
    67,
    1103
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1102.json",
    "draft.md",
    "plan/2026-12-08-pr-1112-hosted.json",
    "plan/2026-12-08-pr-1112-native-final.json",
    "plan/2026-12-08-pr-1112-source.md",
    "plan/2026-12-08-pr-1112-verifier-premerge.json",
    "plan/2026-12-08-pr-1112-verifier-review.json",
    "plan/2026-12-08-recovery-provisional-plan-jit.json",
    "plan/2026-12-08-recovery-provisional-plan.md",
    "plan/2026-12-09-pr-1112-packet-coverage.json",
    "plan/reviews/2026-12-08-pr-1112-coverage-round-1.json",
    "plan/reviews/2026-12-08-pr-1112-hosted-round-1.json",
    "plan/reviews/2026-12-08-pr-1112-local-round-1.md",
    "plan/reviews/2026-12-08-pr-1112-native-proof-round-1.json",
    "plan/reviews/2026-12-08-pr-1112-round-1-disposition.md",
    "plan/reviews/2026-12-08-pr-1112-source-round-1.md",
    "plan/reviews/2026-12-08-pr-1112-verifier-round-1.json",
    "plan/reviews/2026-12-08-recovery-provisional-plan-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-provisional-plan-jit-round-2.md",
    "plan/reviews/2026-12-08-recovery-provisional-plan-jit.md",
    "plan/reviews/2026-12-09-pr-1112-local-verification.md",
    "plan/reviews/2026-12-09-pr-1112-native-proof-index.json",
    "retro/2026-12-08-1102-agent-cost.md",
    "retro/2026-12-08-1102-delivery.md",
    "retro/2026-12-08-1102-grok-usage.json",
    "retro/2026-12-08-1102-implementer-retrospective.md",
    "retro/2026-12-08-1102-landing.json",
    "retro/2026-12-08-1102-native-completion.json"
  ],
  "id": 1102,
  "issue": "https://github.com/kburson/aitm/issues/1102",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Accept an authored Plan on a provisional attempt",
  "trips": []
}
---

# [Core Recovery] Accept an authored Plan on a provisional attempt

[Issue](https://github.com/kburson/aitm/issues/1102)

Permit the exact installed authored Plan and independent C26 acceptance sequence on an active, unbound advisory provisional attempt. Qualify C31 and planning authority for those scoped operations, preserve attempt and clock, and retain stale acceptance and concurrent authored conflict holds.

This prerequisite supports #67. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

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

