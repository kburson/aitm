---
schema: "aitm.story/v0"
id: 1482
title: "Use the current binding after sync during Review promotion"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1482"
parent: null
rank: null
priority: null
children: []
blocking: []
created: "2026-12-28T14:41:14Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-28T15:32:59Z"
---

# Use the current binding after sync during Review promotion

From #1479 under #1455. Sync refreshes path revisions while promotion retains an older binding. Reload the same binding for the capture check. Verify first-attempt promotion and refusal of a stale or missing input.

[Results and cost](retro/signoff.md) · [PR #1483](https://github.com/kburson/aitm/pull/1483)
