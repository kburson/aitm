---
schema: "aitm.story/v0"
id: 871
title: "[External adapters F04 incident replay follow-up] Select the CI replay input filesystem"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/871"
parent: 695
children: []
blocking: [695]
blocked-by: [839]
created: "2026-12-04T02:47:56Z"
updated: "2026-12-04T02:47:56Z"
estimate: {"agent-hours": 1.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the CI replay input filesystem

Select the filesystem for explicit shadow incident replay input. Preserve direct path and symlink semantics, exact bytes, errors and observation routing. Keep live GitHub and SQLite development out of this slice.

[Delivery PR #872](https://github.com/kburson/aitm/pull/872).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).
