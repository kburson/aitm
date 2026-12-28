---
schema: "aitm.story/v0"
id: 880
title: "[External adapters C05 follow-up] Route workspace identity and tree names through the Git adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/880"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T05:31:05Z"
updated: "2026-12-04T05:31:05Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route workspace identity and tree names through the Git adapter

Preserve exact worktree and Git directory identity, canonical path handling,
immutable tree selection, and scope refusal. Keep binding behavior fake-backed
and retire only the three matching legacy guard entries.

[Exact source review and verification](plan/source-review.md).

[Delivery and Agent Cost](retro/delivery.md).
