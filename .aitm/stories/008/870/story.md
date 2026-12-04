---
schema: "aitm.story/v0"
id: 870
title: "[External adapters G01 bootstrap follow-up] Select Git for the Core planning root objects"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/870"
parent: 695
children: []
blocking: [695]
blocked-by: [861]
created: "2026-12-04T02:47:56Z"
updated: "2026-12-04T02:47:56Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select Git for the Core planning root objects

Move empty-tree and parentless planning-root creation into the selected Core Git adapter. Preserve exact object IDs, message, SHA formats, error behavior and bootstrap authority.

[Delivery PR #873](https://github.com/kburson/aitm/pull/873).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).
