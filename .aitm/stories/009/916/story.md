---
schema: "aitm.story/v0"
id: 916
title: "[External adapters C05 follow-up] Route category worker seals through a selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/916"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T07:36:54Z"
updated: "2026-12-04T07:36:54Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route category worker seals through a selected filesystem

Preserve exact worker roster and seal serialization, receipt digests
and refusal order. Keep missing, stale and tampered receipt cases
fake-backed. Retire four matching legacy filesystem rows.
