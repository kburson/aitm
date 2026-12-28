---
schema: "aitm.story/v0"
id: 1184
title: "[M2 H6] Bind draft provisioning and reconcile hosted identity"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1191"
issue: "https://github.com/kburson/aitm/issues/1184"
parent: 524
children: []
blocking: [1185, 1186]
blocked-by: [1178]
created: "2026-12-15T03:57:34Z"
updated: "2026-12-15T05:32:45Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "S"}
origin: ".aitm/stories/005/524/plan/provider.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M2 H6] Bind draft provisioning and reconcile hosted identity

**Done** · [Delivery evidence and Agent Cost](retro/2026-12-14-delivery.md). Earlier backlog status below is historical.

Parent #524 · H6 · 4 implementation agent-hours.

Bind exact operation, role, incarnation, repository, refs and draft. Reconcile uncertainty and duplicates without a second create.

Require installed wheel tests, scoped refusals, private fixture parity and exact composed-tree review under the [amended delivery plan](https://github.com/kburson/aitm/blob/6197f6b043ce8c1693f469ec181a89fb854929d2/.aitm/stories/005/524/plan/provider.md). Synthetic private resources only. Live governed activation remains in #1176.
