---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1372,
  "issue": "https://github.com/kburson/aitm/issues/1372",
  "kind": "story",
  "origin": ".aitm/stories/012/1240/story.md",
  "parent": 1240,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Viewer] D5 · Pin private Core and prove D2 projection parity",
  "trips": []
}
---

# [Viewer] D5 · Pin private Core and prove D2 projection parity

[Issue](https://github.com/kburson/aitm/issues/1372)

Part of #1240. Private local only.

- [x] D5 (3.75 h). Pin the approved private Core export and verify the admission contract before UI work. Implement the TypeScript projection through the #250 adapter. Run all shared D2 fixtures, including restricted visibility, directional gaps, cycle holds, gates, reverse disagreements and shortest witnesses. Register Python and TypeScript parity in CI.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

Delivered by [PR #1376](https://github.com/kburson/aitm/pull/1376) at 655bf31208b8a0a49a3d322c9f0647dc35345724. [Private qualification and signoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1240/retro/qualification.md). Partial Actual 0.0569 hours includes waits.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex and review | Unknown | Unknown | Unknown | Unknown | Unknown |

Shared review usage is recorded once on #1240. No per-story token allocation is available.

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

