---
schema: "aitm.story/v0"
id: 971
title: "[External adapters C05 follow-up] Select filesystem for bounded dashboard evidence reads"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/971"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:59:55Z"
updated: "2026-12-04T09:59:55Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for bounded dashboard evidence reads

Route the exact dashboard regular-file bounded binary input through selected filesystem. Preserve leaf no-follow, nonblocking FIFO refusal, cap and error mappings. Retires two filesystem rows.
