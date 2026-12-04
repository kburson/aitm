---
schema: "aitm.story/v0"
id: 943
title: "[External adapters C05 follow-up] Select Git for verification capture discovery"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/943"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:48:46Z"
updated: "2026-12-04T08:48:46Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select Git for verification capture discovery

Retire four read-only calls while preserving exact worktree paths, index flags,
pinned tree ordering, and cached and extra file membership.
