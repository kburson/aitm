---
schema: "aitm.story/v0"
id: 1461
title: "[Feature request] Explain legacy dependency replacements in migration previews"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1461"
parent: null
rank: null
priority: null
children: []
blocking: []
created: "2026-12-25T19:15:57Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-25T19:16:12Z"
---

# [Feature request] Explain legacy dependency replacements in migration previews

During the inventory for #1456, the journal for #129 recorded that #300 replaced #135. Both current headers and GitHub omit the old dependency. The v0 preview still includes the original pair because earlier reciprocal events remain visible.

Consider recognizing historical replacement and removal spellings and reporting disagreements between events and current headers. Preserve original bytes, refuse ambiguous relationships, and prove the resulting reciprocal graph against a fixture for the superseded link.

Unscheduled discovery only. No priority, rank, parent, dependency or delivery commitment. No authorization to change historical records or GitHub relationships.
