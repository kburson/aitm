---
schema: "aitm.story/v0"
id: 1422
title: "Verify installed native parent delivery against current child proof"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1422"
parent: 1402
rank: 30
priority: "P1"
children: []
blocking: []
blocked-by: [1421]
created: "2026-12-23T05:07:24Z"
updated: "2026-12-23T18:40:03Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary offline qualification"}
origin: ".aitm/stories/014/1402/plan/split.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/parent.md", "plan/delivery-checklist.md", "plan/results.md", "plan/ledger.json"], "attachments": []}
expansions: []
trips: []
---

# Verify installed native parent delivery against current child proof

Parent #1402 · P1 · Rank 30 · M · 4 agent-hours preliminary

Require the installed aggregate path to reject missing or stale child proof. Verify the complete current parent and leaf chains independently, including 14 ordered results each, authenticated fixture receipts, native publication and readback. Report any unsupported interface without crediting live adoption.

Requires #1421. Owner-approved offline qualification only. Use installed private packages, isolated synthetic state and fakes. No hosted trial, automated PR mutation, production data, global install or activation. Require parent Dev, exact independent plan and JIT before Dev. Preserve all real adoption gates.

[Adoption design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/design/adoption.md)

**Assessment only** · No product change or delivery PR. [Installed results](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1422/plan/results.md) · [Signed acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1422/retro/close.md)

**Partial Actual** · 0.1610 executor agent-hours. [Engagement and cost correction](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/retro/aggregate.md)
