---
schema: "aitm.story/v0"
id: 954
title: "[External adapters C05 follow-up] Select Git for continuity marker and exact ref transaction"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/954"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:13:08Z"
updated: "2026-12-04T09:13:08Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select Git for continuity marker and exact ref transaction

Retire three calls for the continuity marker, first-write pin CAS and atomic ref transaction. Preserve expected absence, verification, deletion and recovery.
