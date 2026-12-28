---
{
  "blocked-by": [
    65
  ],
  "blocking": [
    67,
    1146
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1104.json",
    "draft.md",
    "plan/2026-12-08-pr-1116-hosted.json",
    "plan/2026-12-08-pr-1116-native-final.json",
    "plan/2026-12-08-pr-1116-source.md",
    "plan/2026-12-08-pr-1116-verifier-premerge.json",
    "plan/2026-12-08-pr-1116-verifier-review.json",
    "plan/2026-12-08-recovery-directive-jit.json",
    "plan/2026-12-08-recovery-directive.md",
    "plan/2026-12-09-pr-1116-packet-coverage.json",
    "plan/reviews/2026-12-08-recovery-directive-jit-round-1.md",
    "plan/reviews/2026-12-08-recovery-directive-jit-round-2.md",
    "plan/reviews/2026-12-08-recovery-directive-jit.md",
    "plan/reviews/2026-12-09-pr-1116-ci-disposition.md",
    "plan/reviews/2026-12-09-pr-1116-local-verification.md",
    "plan/reviews/2026-12-09-pr-1116-native-proof-index.json",
    "plan/reviews/2026-12-09-pr-1116-replacement-native-proof-index.json",
    "plan/reviews/2026-12-09-pr-1116-replacement-native.md",
    "retro/2026-12-08-1104-agent-cost.md",
    "retro/2026-12-08-1104-delivery.md",
    "retro/2026-12-08-1104-grok-usage.json",
    "retro/2026-12-08-1104-implementer-retrospective.md",
    "retro/2026-12-08-1104-landing.json",
    "retro/2026-12-08-1104-native-completion.json"
  ],
  "id": 1104,
  "issue": "https://github.com/kburson/aitm/issues/1104",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Recovery] Show committed workflow directives in installed Explain",
  "trips": []
}
---

# [Core Recovery] Show committed workflow directives in installed Explain

[Issue](https://github.com/kburson/aitm/issues/1104)

Resolve the applicable registered C92 directive and exact committed Markdown for installed read-only Explain in the configured workflow. Retain scoped authority, provenance, truthful unavailable results, current transition metadata and zero journal writes.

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

