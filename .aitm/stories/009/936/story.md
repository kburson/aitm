---
schema: "aitm.story/v0"
id: 936
title: "[External adapters C05 follow-up] Use selected Git for provider retention blob writes"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/936"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:34:20Z"
updated: "2026-12-04T08:34:20Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Use selected Git for provider retention blob writes

Route two provider retention writes to the selected Git object store.
Preserve the exact bytes, CAS behavior and refusal assertions.
