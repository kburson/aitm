---
{
  "blocked-by": [],
  "blocking": [
    341
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/2026-11-16-head-a80b4420.md",
    "plan/reviews/2026-11-16-head-fcd1d745.md",
    "retro/2026-11-16-delivery.md"
  ],
  "id": 340,
  "issue": "https://github.com/kburson/aitm/issues/340",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-pr-feedback-replacement.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Make a coarse path map the required PR check",
  "trips": []
}
---

# [#133] Make a coarse path map the required PR check

[Issue](https://github.com/kburson/aitm/issues/340)

[GitHub issue #340](https://github.com/kburson/aitm/issues/340) · [Parent #133](../../001/133/story.md) · [Replacement](../../001/133/plan/2026-11-16-133-pr-feedback-replacement.md)

Rank 180. 4 implementation agent-hours, M, P1. No predecessor.

Make a maintained path-to-test map the required check for an ordinary pull request. The trusted workflow reads the changed paths and chooses the tests. The candidate process does not. A mapped source or fixture change runs the mapped tests. A change to the map, a workflow, shared test setup, or an unmapped executable path runs the full suite.

#339 showed the stock selector refusing 250 unclassified tests. A pinned fixture-to-module run then caught the same failure locally in 1m 26s. This story ships that explicit map as the live pull-request check. It does not build a proof-grade selector, a scheduled backstop, or a merge hold.

The full suite remains the trunk backstop and the fallback. It may take up to 20 minutes. The existing three pytest-xdist workers stay on that full suite.

## Done when

- An ordinary mapped change is required to pass the mapped tests.
- An unmapped or control change is required to pass the full suite.
- Both results are the live pull-request check.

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

