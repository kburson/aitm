---
schema: "aitm.story/v0"
id: 941
title: "[External adapters C05 follow-up] Select filesystem custody for fast-shadow workspace snapshots"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/941"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:46:36Z"
updated: "2026-12-04T08:46:36Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem custody for fast-shadow workspace snapshots

Retire five direct operations by selecting filesystem custody for scratch,
archive materialization and exact checkout observations. Preserve the data
filter, raw bytes and modes, path ordering, and lazy file reads.
