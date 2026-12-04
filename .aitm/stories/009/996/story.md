---
schema: "aitm.story/v0"
id: 996
title: "[External adapters C05 follow-up] Select Git for incremental index changes"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/996"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T10:25:24Z"
updated: "2026-12-04T10:25:24Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select Git for incremental index changes

Reuse selected changed-path records for incremental index maintenance while preserving exact trees, removed paths and conservative fallbacks. Retires one Git fingerprint.
