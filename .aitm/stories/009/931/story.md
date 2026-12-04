---
schema: "aitm.story/v0"
id: 931
title: "[External adapters C05 follow-up] Route pinned draft subtree lookups through the selected repository"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/931"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:21:29Z"
updated: "2026-12-04T08:21:29Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route pinned draft subtree lookups through the selected repository

Preserve exact single-call tree/path lookup, result framing and
failure behavior for discard, replay and graduation. Retire three
legacy Git rows and keep existing fake policy assertions.
