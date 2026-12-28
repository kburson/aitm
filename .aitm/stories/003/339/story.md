---
{
  "blocked-by": [
    337
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-339.json",
    "plan/2026-11-16-339-exact-pr-feedback-plan.md",
    "plan/2026-11-16-339-exact-pr-feedback-results.md",
    "plan/2026-11-16-339-preflight-recovery.md",
    "plan/qualification-summary.json",
    "plan/reproduction.md",
    "plan/start.json"
  ],
  "id": 339,
  "issue": "https://github.com/kburson/aitm/issues/339",
  "kind": "story",
  "origin": ".aitm/stories/003/337/plan/2026-11-15-337-full-pr-and-rollback-results.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Shorten and remeasure exact PR feedback",
  "trips": []
}
---

# [#133] Shorten and remeasure exact PR feedback

[Issue](https://github.com/kburson/aitm/issues/339)

Parent #133. Required predecessor #337, delivered. Rank 170, 4 implementation agent-hours, M, P2.

Use #337's retained production baseline and a protected shadow implementation to shorten GitHub PR feedback from exact candidate publication to trusted full verification. Predeclare matched baseline and candidate cohorts, workload and identity, timing endpoints, and evidence completeness before comparison. Retain native queue, validation, artifact, verifier, failure, retry and timing evidence. Verify collection, all required checks, coverage, wheel smoke, signed evidence and exact revision binding. Obtain independent review of the exact evidence packet.

Production #103, its required checks and verifier remain authoritative. Any proposed faster path remains shadow-only.

[Delivered #337 qualification](https://github.com/kburson/aitm/blob/c34a9a9fba8406bf40115edfd7c7f939b6b2529d/.aitm/stories/003/337/plan/2026-11-15-337-full-pr-and-rollback-results.md).

## Pickup

[Verified native Dev state, rank and dependency](plan/start.json).

## Paired exact PR feedback qualification

[Plan](plan/2026-11-16-339-exact-pr-feedback-plan.md) · [Recorded local TIA refusal and recovery](plan/2026-11-16-339-preflight-recovery.md) · [Results](plan/2026-11-16-339-exact-pr-feedback-results.md) · [Evidence manifest](plan/SHA256SUMS).

## Replaced scope

On 2026-11-16 the owner replaced this unfinished scope. The record and any evidence stay. [Replacement](../../001/133/plan/2026-11-16-133-pr-feedback-replacement.md).

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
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

