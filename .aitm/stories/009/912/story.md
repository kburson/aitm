---
schema: "aitm.story/v0"
id: 912
title: "[External adapters C05 follow-up] Route control inbox custody through the selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/912"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T07:27:34Z"
updated: "2026-12-04T07:27:34Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route control inbox custody through the selected filesystem

Preserve queue locking, exact retirement, retry directory sync and
disappearing publication readback. Keep the policy fake-backed and
retain native custody evidence. Retire five legacy filesystem rows.
