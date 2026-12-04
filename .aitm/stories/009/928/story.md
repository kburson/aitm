---
schema: "aitm.story/v0"
id: 928
title: "[External adapters C05 follow-up] Route CLI store anchors through the selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/928"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:10:51Z"
updated: "2026-12-04T08:10:51Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route CLI store anchors through the selected filesystem

Preserve exact StoreAnchor path, bytes and parsed outcomes across
five installed CLI routes. Retain missing/invalid and no-checkout
assertions and retire five legacy filesystem rows.
