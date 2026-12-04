---
schema: "aitm.story/v0"
id: 978
title: "[External adapters C05 follow-up] Select filesystem for bounded isolated pilot input custody"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/978"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:59:55Z"
updated: "2026-12-04T09:59:55Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for bounded isolated pilot input custody

Route the pilot’s selected private descriptor open and validation through the existing narrow filesystem. Retain ACL, no-follow, bounded read and inode checks. Retires two filesystem rows. Inert fixtures only.
