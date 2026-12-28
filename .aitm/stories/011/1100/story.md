---
{
  "blocked-by": [
    1099
  ],
  "blocking": [
    57,
    1101,
    1121
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1100.json",
    "draft.md",
    "plan/2026-12-08-pr-1108-hosted.json",
    "plan/2026-12-08-pr-1108-native-final.json",
    "plan/2026-12-08-pr-1108-source.md",
    "plan/2026-12-08-pr-1108-verifier-premerge.json",
    "plan/2026-12-08-pr-1108-verifier-review.json",
    "plan/2026-12-08-recovery-completion-jit.json",
    "plan/2026-12-08-recovery-completion.md",
    "plan/reviews/2026-12-08-recovery-completion-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-completion-jit-round-2.md",
    "plan/reviews/2026-12-08-recovery-completion-jit.md",
    "plan/reviews/2026-12-09-pr-1108-local-verification.md",
    "plan/reviews/2026-12-09-pr-1108-native-proof-index.json",
    "retro/2026-12-08-1100-agent-cost.md",
    "retro/2026-12-08-1100-delivery.md",
    "retro/2026-12-08-1100-grok-usage.json",
    "retro/2026-12-08-1100-implementer-retrospective.md",
    "retro/2026-12-08-1100-landing.json",
    "retro/2026-12-08-1100-native-completion.json"
  ],
  "id": 1100,
  "issue": "https://github.com/kburson/aitm/issues/1100",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Activate rerun or restore exact stopped review proof",
  "trips": []
}
---

# [Core Recovery] Activate rerun or restore exact stopped review proof

[Issue](https://github.com/kburson/aitm/issues/1100)

Activate a current independent verdict from exact managed recovery evidence, or project original stopped proof with zero additional usage. Preserve the original proof, attempt and immutable review identity and expose a typed completion basis without granting delivery writes.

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

