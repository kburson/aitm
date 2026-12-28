---
{
  "blocked-by": [
    1100
  ],
  "blocking": [
    57
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1101.json",
    "draft.md",
    "plan/2026-12-08-pr-1109-hosted.json",
    "plan/2026-12-08-pr-1109-native-final.json",
    "plan/2026-12-08-pr-1109-source.md",
    "plan/2026-12-08-pr-1109-verifier-premerge.json",
    "plan/2026-12-08-pr-1109-verifier-review.json",
    "plan/2026-12-08-recovery-signoff-jit.json",
    "plan/2026-12-08-recovery-signoff.md",
    "plan/2026-12-09-pr-1109-packet-coverage.json",
    "plan/reviews/2026-12-08-recovery-signoff-jit.md",
    "plan/reviews/2026-12-09-pr-1109-frozen-history-negatives.json",
    "plan/reviews/2026-12-09-pr-1109-live-refusals.json",
    "plan/reviews/2026-12-09-pr-1109-local-verification.md",
    "plan/reviews/2026-12-09-pr-1109-native-proof-index.json",
    "retro/2026-12-08-1101-agent-cost.md",
    "retro/2026-12-08-1101-delivery.md",
    "retro/2026-12-08-1101-grok-usage.json",
    "retro/2026-12-08-1101-implementer-retrospective.md",
    "retro/2026-12-08-1101-landing.json",
    "retro/2026-12-08-1101-native-completion.json"
  ],
  "id": 1101,
  "issue": "https://github.com/kburson/aitm/issues/1101",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Observe recovered delivery and replay authored sign-off",
  "trips": []
}
---

# [Core Recovery] Observe recovered delivery and replay authored sign-off

[Issue](https://github.com/kburson/aitm/issues/1101)

Use the exact activated recovery proof for observation-only C39 Git delivery and atomic authored C42 sign-off. Replay original and replacement close operations from their exact evidence, preserving prior closure, timing and source. Keep C40 and C41 delivery mutation fenced.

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

