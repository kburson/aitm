---
schema: "aitm.story/v0"
id: 1481
title: "Batch legacy planning history reads when creating a draft"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1481"
parent: null
rank: null
priority: null
children: []
blocking: []
created: "2026-12-28T14:41:13Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-28T15:32:59Z"
---

# Batch legacy planning history reads when creating a draft

From #1478 under #1455. A draft repeatedly starts Git once per historical parent. Use the existing batch reader and preserve parent checks. Verify a wrong parent is rejected and a draft publishes on the 5,522-commit copy. Record elapsed time.

[Results and cost](retro/signoff.md) · [PR #1483](https://github.com/kburson/aitm/pull/1483)
