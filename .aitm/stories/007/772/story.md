---
{
  "blocked-by": [
    661
  ],
  "blocking": [
    695,
    778
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 772,
  "issue": "https://github.com/kburson/aitm/issues/772",
  "kind": "story",
  "origin": ".aitm/stories/007/772/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F05 follow-up] Route Usage transcript directory discovery through the filesystem adapter",
  "trips": []
}
---

# [External adapters F05 follow-up] Route Usage transcript directory discovery through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/772)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/772)

Part of #642. C05 source reconciliation found remaining raw native filesystem operations in `packages/aitm-usage/src/aitm_usage/sources/scan.py` after private host selection moved.

**Interface** · Usage transcript discovery filesystem
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #661 selected host filesystem
**Blocks** · #695 topology reconciliation

- [ ] Route descriptor-safe directory traversal, inventory/catalog metadata, and exact native membership/readback for `_directory`, `_transcripts`, `_capture_locator_presence`, `_complete_catalog`, and `_revalidate_catalog` through a typed filesystem boundary. Preserve no-follow behavior, exact native spelling, bounded inventory and same-inode race detection.
- [ ] Keep source eligibility, privacy pseudonyms, selection, checkpoint and replay decisions in their existing application owners. Retain actual directory and membership substitution proof and use fakes for policy. The exact open transcript-stream, positional read and snapshot-identity path may remain for a separately scoped successor if the combined work exceeds four hours.
- [ ] Retire exact owned guard rows and verify focused, signed candidate and exact landed trunk results.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:36:58Z` and the exact landed tree.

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

