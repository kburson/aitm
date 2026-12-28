---
schema: "aitm.story/v0"
id: 884
title: "[External adapters C05 follow-up] Route workspace branch claims through selected Git adapters"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/884"
parent: 695
children: []
blocking: [695]
blocked-by: [880]
created: "2026-12-04T05:53:53Z"
updated: "2026-12-04T05:53:53Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route workspace branch claims through selected Git adapters

Preserve branch validation, exact object kind and atomic branch and
ownership-marker creation through the selected Git adapter. Retire the
three matching guard fingerprints. Reuse the native atomic ref proof
and keep workspace binding workflow assertions fake-backed.

[Delivery and Agent Cost](retro/delivery.md).
