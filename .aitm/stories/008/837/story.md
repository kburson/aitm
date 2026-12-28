---
{
  "blocked-by": [
    653
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 837,
  "issue": "https://github.com/kburson/aitm/issues/837",
  "kind": "story",
  "origin": ".aitm/stories/008/837/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G06 literal route budget follow-up] Reduce redundant Git probes for Usage leased file publication",
  "trips": []
}
---

# [External adapters G06 literal route budget follow-up] Reduce redundant Git probes for Usage leased file publication

[Issue](https://github.com/kburson/aitm/issues/837)

Part of #642 and required for #694. Depends on #653. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use one bounded selected Git configuration read for the simple exact local file route. Fast-path only when the complete relevant record set establishes one exact fetch URL, no distinct push URL and no rewrites. Use existing full route checks for ambiguous or configured network routes; keep refusal and retry behavior, uncached call-time authority, exact lease and successful native object transfer, existing readback tests and all descendant accounting.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:59:07Z` and the exact landed tree.

<details><summary>State history</summary>

```json
[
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

