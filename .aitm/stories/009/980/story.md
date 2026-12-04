---
schema: "aitm.story/v0"
id: 980
title: "[External adapters C05 follow-up] Select filesystem for CI path-map inputs"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/980"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T10:01:06Z"
updated: "2026-12-04T10:01:06Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select filesystem for CI path-map inputs

Use one exact private UTF-8 filesystem adapter for the map, compare and changed-path inputs. Preserve validation order, text and error behavior, command modes, output and standalone trusted-base execution. Retires three filesystem rows.
