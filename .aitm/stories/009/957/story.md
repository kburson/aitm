---
schema: "aitm.story/v0"
id: 957
title: "[External adapters C05 follow-up] Select Git for transformation object materialization"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/957"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:19:48Z"
updated: "2026-12-04T09:19:48Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select Git for transformation object materialization

Retire the three exact construction, pack write and pack import operations. Preserve binary objects, pinned exclusion order, source and target custody.
