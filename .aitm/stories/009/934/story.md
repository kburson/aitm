---
schema: "aitm.story/v0"
id: 934
title: "[External adapters C05 follow-up] Route private wake scheduler reads and sync through the selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/934"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:30:02Z"
updated: "2026-12-04T08:30:02Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route private wake scheduler reads and sync through the selected filesystem

Retire three direct descriptor operations. Preserve lock, seal, refusal,
durability, and revalidation order through the selected private filesystem.
