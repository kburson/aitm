---
schema: "aitm.story/v0"
id: 975
title: "[External adapters C05 follow-up] Select filesystem for isolated pilot scratch directories"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/975"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T09:53:28Z"
updated: "2026-12-04T09:53:28Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for isolated pilot scratch directories

Retire three private scratch directory calls, preserving exact names, ordering, exclusive 0700 custody and inert offline verification.
