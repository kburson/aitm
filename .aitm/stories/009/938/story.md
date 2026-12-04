---
schema: "aitm.story/v0"
id: 938
title: "[External adapters C05 follow-up] Select private filesystem for scope-grant revisions"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/938"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T08:37:56Z"
updated: "2026-12-04T08:37:56Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select private filesystem for scope-grant revisions

Retire four raw filesystem calls covering revision enumeration and durability. Preserve sealed bytes, lock and pin custody, and publish-before-retire order.
