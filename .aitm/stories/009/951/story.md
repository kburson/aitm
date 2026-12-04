---
schema: "aitm.story/v0"
id: 951
title: "[External adapters C05 follow-up] Select uv workspace sync for category and fast shadow"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/951"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:09:09Z"
updated: "2026-12-04T09:09:09Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select uv workspace sync for category and fast shadow

Retire two process rows while preserving command lookup, child env,
config, cwd, output and failure. Keep the existing TIA operation contract.
