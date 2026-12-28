---
{
  "blocked-by": [
    1097
  ],
  "blocking": [
    57,
    1099
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1098.json",
    "draft.md",
    "plan/2026-12-08-pr-1106-hosted.json",
    "plan/2026-12-08-pr-1106-native-final.json",
    "plan/2026-12-08-pr-1106-source.md",
    "plan/2026-12-08-pr-1106-verifier-premerge.json",
    "plan/2026-12-08-pr-1106-verifier-review.json",
    "plan/2026-12-08-recovery-custody-jit.json",
    "plan/2026-12-08-recovery-custody.md",
    "plan/reviews/2026-12-08-pr-1106-round-1-disposition.md",
    "plan/reviews/2026-12-08-pr-1106-source-round-1.md",
    "plan/reviews/2026-12-08-recovery-custody-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-custody-jit-round-2.md",
    "plan/reviews/2026-12-08-recovery-custody-jit.md",
    "plan/reviews/2026-12-09-pr-1106-local-verification.md",
    "plan/reviews/2026-12-09-pr-1106-native-proof-index.json",
    "plan/reviews/2026-12-09-pr-1106-replacement-native-proof-index.json",
    "plan/reviews/2026-12-09-pr-1106-replacement-native.md",
    "retro/2026-12-08-1098-agent-cost.md",
    "retro/2026-12-08-1098-delivery.md",
    "retro/2026-12-08-1098-grok-usage.json",
    "retro/2026-12-08-1098-implementer-retrospective.md",
    "retro/2026-12-08-1098-landing.json",
    "retro/2026-12-08-1098-native-completion.json"
  ],
  "id": 1098,
  "issue": "https://github.com/kburson/aitm/issues/1098",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Open and consume single-use evidence authority",
  "trips": []
}
---

# [Core Recovery] Open and consume single-use evidence authority

[Issue](https://github.com/kburson/aitm/issues/1098)

Use the qualified terminal checkpoint and committed evidence edge to reopen the same attempt. Publish and consume one scoped evidence holder in anchored planning, retain original generation and timing lineage, and fence stale, repeated, foreign and mutating requests. Provide the installed reopen and evidence-bind paths.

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

