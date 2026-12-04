---
schema: "aitm.story/v0"
id: 976
title: "[External adapters C05 follow-up] Select filesystem for verification run and manifest custody"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/976"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:53:28Z"
updated: "2026-12-04T09:53:28Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for verification run and manifest custody

Retire three run-directory and manifest publication calls. Preserve exact mode, directory exclusivity, manifest digest ordering and raw bytes.
