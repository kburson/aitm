---
{
  "blocked-by": [
    1091
  ],
  "blocking": [
    57,
    1098
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1097.json",
    "draft.md",
    "plan/2026-12-08-pr-1105-hosted.json",
    "plan/2026-12-08-pr-1105-native-final.json",
    "plan/2026-12-08-pr-1105-source.md",
    "plan/2026-12-08-pr-1105-verifier-premerge.json",
    "plan/2026-12-08-pr-1105-verifier-review.json",
    "plan/2026-12-08-recovery-terminal-jit.json",
    "plan/2026-12-08-recovery-terminal.md",
    "plan/2026-12-09-pr-1105-candidate.json",
    "plan/2026-12-09-pr-1105-replacement-candidate.json",
    "plan/reviews/2026-12-08-pr-1105-round-1-disposition.md",
    "plan/reviews/2026-12-08-pr-1105-source-round-1.md",
    "plan/reviews/2026-12-08-recovery-terminal-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-terminal-jit.md",
    "plan/reviews/2026-12-09-pr-1105-source-replacement-native.md",
    "retro/2026-12-08-1097-agent-cost.md",
    "retro/2026-12-08-1097-delivery.md",
    "retro/2026-12-08-1097-grok-usage.json",
    "retro/2026-12-08-1097-implementer-retrospective.md",
    "retro/2026-12-08-1097-landing.json",
    "retro/2026-12-08-1097-native-completion.json"
  ],
  "id": 1097,
  "issue": "https://github.com/kburson/aitm/issues/1097",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Pin ordinary unverified closure source and configure evidence reopen",
  "trips": []
}
---

# [Core Recovery] Pin ordinary unverified closure source and configure evidence reopen

[Issue](https://github.com/kburson/aitm/issues/1097)

Retain the exact ordinary work ref, terminal commit and tree on an eligible authored unverified close. Authenticate that checkpoint from the original close operation. Admit a distinct configured evidence-only terminal to Review edge without changing normal Review entry or older closure history.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3.9 agent-hours**, size S, P1. Accepted plan estimate in plan/2026-12-08-recovery-terminal.md. Hosted CI wait stays outside this figure. This figure is an estimate, not measured actual time.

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

