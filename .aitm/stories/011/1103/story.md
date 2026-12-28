---
{
  "blocked-by": [
    1102
  ],
  "blocking": [
    67
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1103.json",
    "draft.md",
    "plan/2026-12-08-pr-1115-hosted.json",
    "plan/2026-12-08-pr-1115-native-final.json",
    "plan/2026-12-08-pr-1115-source.md",
    "plan/2026-12-08-pr-1115-verifier-premerge.json",
    "plan/2026-12-08-pr-1115-verifier-review.json",
    "plan/2026-12-08-recovery-provisional-binding-jit.json",
    "plan/2026-12-08-recovery-provisional-binding.md",
    "plan/2026-12-09-pr-1115-packet-coverage.json",
    "plan/reviews/2026-12-08-recovery-provisional-binding-jit.md",
    "plan/reviews/2026-12-09-pr-1115-ci-disposition.md",
    "plan/reviews/2026-12-09-pr-1115-local-verification.md",
    "plan/reviews/2026-12-09-pr-1115-native-proof-index.json",
    "retro/2026-12-08-1103-agent-cost.md",
    "retro/2026-12-08-1103-delivery.md",
    "retro/2026-12-08-1103-grok-usage.json",
    "retro/2026-12-08-1103-implementer-retrospective.md",
    "retro/2026-12-08-1103-landing.json",
    "retro/2026-12-08-1103-native-completion.json"
  ],
  "id": 1103,
  "issue": "https://github.com/kburson/aitm/issues/1103",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Adopt the exact provisional implementation attempt",
  "trips": []
}
---

# [Core Recovery] Adopt the exact provisional implementation attempt

[Issue](https://github.com/kburson/aitm/issues/1103)

Qualify the first typed implementation holder on the same already-open provisional attempt after accepted Plan evidence. Publish exact C16 lineage and C27 attempt reconciliation without restarting time. Refuse stale, occupied, unaccepted or incompatible requests before any branch or worktree effect.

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

