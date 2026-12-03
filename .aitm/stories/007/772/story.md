---
schema: "aitm.story/v0"
id: 772
title: "[External adapters F05 follow-up] Route Usage transcript directory discovery through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/772"
parent: 642
children: []
blocking: [695, 778]
blocked-by: [661]
created: "2026-12-03T07:00:17Z"
updated: "2026-12-03T07:33:27Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage transcript directory discovery through the filesystem adapter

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
