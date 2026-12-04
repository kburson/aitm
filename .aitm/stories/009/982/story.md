---
schema: "aitm.story/v0"
id: 982
title: "[External adapters C05 follow-up] Select filesystem for Core CLI input bytes"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/982"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T10:02:55Z"
updated: "2026-12-04T10:02:55Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for Core CLI input bytes

Retire four direct CLI filesystem reads for managed intent, description and split scope, and idea or draft body. Preserve exact bytes, corresponding newline behavior and error outcomes.
