---
schema: "aitm.story/v0"
id: 1476
title: "[Story] Simplify signoff to one audit commit per story or epic"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1476"
parent: null
rank: null
priority: null
children: []
blocking: []
created: "2026-12-28T06:05:27Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md", "plan/1475-on-1476.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-28T07:57:32Z"
---

# Simplify signoff to one audit commit per story or epic

Part of #1455. In #1475, three field updates took nearly 15 minutes and ten planning commits. Spike E recovered from an interruption with one audit commit in an offline prototype.

As the owner, I want one clear record of what changed when I sign off a story or epic.

- [x] Read the project values, apply only needed changes and verify the results. Publish one audit commit per signoff with the subject, actor, time, operation, original and final values, and outcomes. No per-field signatures or proposal, claim and confirmation commits.
- [x] Keep the original values locally until publication. Interrupt after two writes, restart and verify only missing changes run. Retrying a completed signoff adds no writes or commits. A rejected write prevents successful signoff.
- [x] Rerun #1475 on the installed build using disconnected copies. Close the child, promote and close the parent. Verify both terminal states, all 14 existing checks per subject, receipts, no pending effects and one audit commit each. Missing or stale child evidence must prevent parent closure. Report elapsed times.

Scope is signoff only. No live operations.

[Delivery and verification](plan/delivery-checklist.md) · [Agent Cost](retro/signoff.md)
