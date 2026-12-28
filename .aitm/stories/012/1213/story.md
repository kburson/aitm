---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-16-delivery.md",
    "retro/checks.json",
    "retro/final-verifier.json",
    "retro/post.json",
    "retro/reviews.md"
  ],
  "id": 1213,
  "issue": "https://github.com/kburson/aitm/issues/1213",
  "kind": "story",
  "origin": ".aitm/stories/012/1213/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Keep ordinary story CI on Linux and defer native qualification to independent sweeps",
  "trips": []
}
---

# Keep ordinary story CI on Linux and defer native qualification to independent sweeps

[Issue](https://github.com/kburson/aitm/issues/1213)

[Issue 1213](https://github.com/kburson/aitm/issues/1213)

As a story owner I want ordinary PR and landed story CI to finish on Linux without waiting for hosted macOS or Windows capacity. PR #1212 required three inventory attempts.

- Preserve the required Integration cap and #1045 coverage floor check, exact 8% ceiling and per-file thresholds. Verify the full cross-platform union independently.
- Run native inventory and installed wheel comparisons on scheduled trunk and manual validation. Retain full release evidence and separate confirmed failures from queue delays.
- Coordinate with draft #1169 and guard against native dependencies returning to story jobs.
- Verify candidate CI, reviews and landed behavior. Record deferred native evidence.

Build on #1169 d9ac26c58 with the short PR CLI profile. Retain installed native tests for full sweeps and releases. Require Linux collection, charge Darwin-only catalog integration cases and withhold unverified unit credit. Independently reconcile both actual inventories on trunk. Linux and Darwin receipts for PR #1212 differed only by two Darwin-only unit nodes and 13 Linux-only nodes.

**Done** · [Linked PR #1214](https://github.com/kburson/aitm/pull/1214) · [Evidence and Agent Cost](retro/2026-12-16-delivery.md)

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

