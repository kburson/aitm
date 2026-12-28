---
{
  "blocked-by": [
    38,
    1114
  ],
  "blocking": [
    66
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1113.json",
    "draft.md",
    "plan/2026-12-08-cli-compat-c29-jit.json",
    "plan/2026-12-08-cli-compat-c29.md",
    "plan/2026-12-08-pr-1119-hosted.json",
    "plan/2026-12-08-pr-1119-native-final.json",
    "plan/2026-12-08-pr-1119-source.md",
    "plan/2026-12-08-pr-1119-verifier-premerge.json",
    "plan/2026-12-08-pr-1119-verifier-review.json",
    "plan/2026-12-09-pr-1119-packet-coverage.json",
    "plan/reviews/2026-12-08-cli-compat-c29-jit.md",
    "plan/reviews/2026-12-09-pr-1119-local-verification.md",
    "plan/reviews/2026-12-09-pr-1119-native-proof-index.json",
    "retro/2026-12-08-1113-agent-cost.md",
    "retro/2026-12-08-1113-delivery.md",
    "retro/2026-12-08-1113-grok-usage.json",
    "retro/2026-12-08-1113-implementer-retrospective.md",
    "retro/2026-12-08-1113-landing.json",
    "retro/2026-12-08-1113-native-completion.json"
  ],
  "id": 1113,
  "issue": "https://github.com/kburson/aitm/issues/1113",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C29 CLI] Accept --of for duplicate",
  "trips": []
}
---

# [Core C29 CLI] Accept --of for duplicate

[Issue](https://github.com/kburson/aitm/issues/1113)

Restore installed duplicate --of as a compatibility spelling for --replacement, with identical replacement, reason, holder and cycle checks. Preserve supersede’s existing option contract.

This producer supports #66. [Authorized scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md)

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

