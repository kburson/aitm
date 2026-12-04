---
schema: "aitm.story/v0"
id: 953
title: "[External adapters C05 follow-up] Select supervisor lease and cleanup filesystem operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/953"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:13:08Z"
updated: "2026-12-04T09:13:08Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select supervisor lease and cleanup filesystem operations

Retire three calls for lease, exact unlink and sync. Preserve descriptor lifetime and owner recovery, with the existing offline Linux reap witness.
