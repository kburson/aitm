---
schema: "aitm.story/v0"
id: 904
title: "[External adapters C05 follow-up] Route routing journal durability through the selected private filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/904"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T07:04:25Z"
updated: "2026-12-04T07:04:25Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route routing journal durability through the selected private filesystem

Preserve descriptor custody and sync order across the database,
sidecars, directory and parent. Keep the explicit recovery assertions,
the native reopening witness and selected fake filesystem assertions.
Retire the five matching legacy rows.
