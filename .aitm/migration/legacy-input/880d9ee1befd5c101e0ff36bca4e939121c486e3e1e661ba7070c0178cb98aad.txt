---
schema: "aitm.story/v0"
id: 892
title: "[External adapters C05 follow-up] Route installation descriptor reads through the state filesystem"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/892"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T06:27:37Z"
updated: "2026-12-04T06:27:37Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route installation descriptor reads through the state filesystem

Preserve exact explicit and anchored path selection, raw bytes, duplicate
field and authority handling, and reconfiguration refusal. Reuse the
native state bytes test. Retire two corresponding filesystem guard rows.

[Delivery and Agent Cost](retro/delivery.md).
