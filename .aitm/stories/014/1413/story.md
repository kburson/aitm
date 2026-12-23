---
schema: "aitm.story/v0"
id: 1413
title: "Bind the installed local coordinator to a single-use GitHub broker"
kind: "story"
state: "test"
issue: "https://github.com/kburson/aitm/issues/1413"
parent: 1
priority: "P1"
children: []
blocking: [1176, 1414]
created: "2026-12-23T01:41:46Z"
updated: "2026-12-23T02:26:48Z"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1176"
files: {"events": "events.jsonl", "plan": ["plan/delivery-checklist.md", "plan/2026-12-23-1413-ready.md", "plan/2026-12-23-1413-adapter.md"]}
expansions: []
trips: []
blocked-by: [1412]
last-branch: "planning"
rank: 348.1
---

# Bind the installed local coordinator to a single-use GitHub broker

Parent #1 · P1 · Rank 348.1 · Prerequisite for #1176 · 4 agent-hours · M

- [ ] Exercise one readiness operation through installed Core and #1401 with a separately authorized local broker. Pin installation, policy, role, attempt, scope and current host evidence.
- [ ] Reject wrong actor, changed operation, expiry, stop and replay. Prove durable one-send recovery with independent fresh reads. Preserve unmounted refusal.
- [ ] Use provider-neutral agent roles on one Mac. No required GitHub App. Live operation proof belongs to #1176 on approved resources.

Delivery status · Test · [Draft PR #1416](https://github.com/kburson/aitm/pull/1416) at f263818a684dbfe84219faf0f29e177417cdab31. Rechecking the SQLite adapter declaration and uncertain storage handling. 348 provider tests and four installed probes passed.
