---
{
  "blocked-by": [
    1084
  ],
  "blocking": [
    52
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1085.json",
    "draft.md",
    "plan/2026-12-08-pr-1092-candidate.json",
    "plan/2026-12-08-pr-1092-hosted.json",
    "plan/2026-12-08-pr-1092-native-final.json",
    "plan/2026-12-08-pr-1092-replacement-candidate.json",
    "plan/2026-12-08-pr-1092-replacement-local.json",
    "plan/2026-12-08-pr-1092-source.md",
    "plan/2026-12-08-pr-1092-verifier-premerge.json",
    "plan/2026-12-08-pr-1092-verifier-review.json",
    "plan/2026-12-08-spike-closeout-jit.json",
    "plan/2026-12-08-spike-closeout.md",
    "plan/reviews/2026-12-08-spike-closeout-jit-round-1.md",
    "plan/reviews/2026-12-08-spike-closeout-jit.md",
    "plan/reviews/2026-12-09-pr-1092-ci-disposition.md",
    "plan/reviews/2026-12-09-pr-1092-initial-ci.json",
    "plan/reviews/2026-12-09-pr-1092-local-verification.md",
    "plan/reviews/2026-12-09-pr-1092-replacement-native.md",
    "retro/2026-12-08-1085-agent-cost.md",
    "retro/2026-12-08-1085-delivery.md",
    "retro/2026-12-08-1085-grok-usage.json",
    "retro/2026-12-08-1085-implementer-retrospective.md",
    "retro/2026-12-08-1085-landing.json",
    "retro/2026-12-08-1085-native-completion.json"
  ],
  "id": 1085,
  "issue": "https://github.com/kburson/aitm/issues/1085",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core Spike] Verify Spike archive delivery and atomic sign-off",
  "trips": []
}
---

# [Core Spike] Verify Spike archive delivery and atomic sign-off

[Issue](https://github.com/kburson/aitm/issues/1085)

## Scope

Compose the installed Spike archive route and exact-target observation with atomic authored sign-off, retained proof, and restart replay. Prove missing or stale archive data, changed bytes, and mismatched authority hold completion.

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

