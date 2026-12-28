---
{
  "blocked-by": [
    1244
  ],
  "blocking": [
    1248
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/owner-mapping.md",
    "plan/reviews/grok-0023b173f.md",
    "plan/reviews/grok-06a287105.md",
    "plan/reviews/grok-b64ba2b66.md",
    "plan/reviews/source.md",
    "retro/agent-cost.md",
    "retro/delivery.md",
    "retro/pr-checks.json",
    "retro/qualification.json",
    "retro/verified-pr.json"
  ],
  "id": 1247,
  "issue": "https://github.com/kburson/aitm/issues/1247",
  "kind": "story",
  "origin": ".aitm/stories/012/1243/story.md",
  "parent": 1243,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Adoption] Bind Project 24 fields, evidence sources and outcome policies",
  "trips": []
}
---

# [Adoption] Bind Project 24 fields, evidence sources and outcome policies

[Issue](https://github.com/kburson/aitm/issues/1247)

Parent #1243 · P1 · Rank 40 · L · Preliminary 6 implementation agent-hours. Prioritize before the next delivery wave.

Supply trusted expectations for all fourteen checks and document how to resolve evidence gaps.

Blocked by #1244.

## Acceptance criteria

- [x] Verify all seven Disposition names and IDs through the REST field definition. Cover empty GraphQL options, missing and duplicate mappings, and nonterminal choices.
- [x] Bind native PR evidence, sizing revisions, timing, approved coverage, cost series, signer and retrospective, dependency graph and child proof. Unknown cost remains blank with reason and exclusion.
- [x] Test shared allocation, overflow, reopened children and conflicts. Keep planning declarations separate from active projections.
- [x] Validate BLOCKED, Delivered, Discarded, Duplicate, Replaced, Incorporated and Deferred. Confirm both the issue-backed field definition and explicitly requested item values.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)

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

