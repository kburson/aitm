---
schema: "aitm.story/v0"
id: 948
title: "[External adapters C05 follow-up] Select private filesystem for install staging and prune"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/948"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:01:56Z"
updated: "2026-12-04T09:01:56Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select private filesystem for install staging and prune

Preserve exclusive staging and verified pinned-parent removal. Retire
three exact calls and keep existing dry-run and recovery assertions.
