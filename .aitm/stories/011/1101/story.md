---
schema: "aitm.story/v0"
id: 1101
title: "[Core Recovery] Observe recovered delivery and replay authored sign-off"
kind: "story"
state: "ready-for-plan"
issue: "https://github.com/kburson/aitm/issues/1101"
parent: 487
children: []
blocking: [57]
blocked-by: [1100]
created: "2026-12-09T12:15:56Z"
updated: "2026-12-09T12:20:27Z"
last-branch: "planning"
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Core Recovery] Observe recovered delivery and replay authored sign-off

Use the exact activated recovery proof for observation-only C39 Git delivery and atomic authored C42 sign-off. Replay original and replacement close operations from their exact evidence, preserving prior closure, timing and source. Keep C40 and C41 delivery mutation fenced.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)
