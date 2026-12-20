---
schema: "aitm.story/v0"
id: 1360
title: "Local 4 · Bind local receipts to the actual check and result"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1360"
parent: 1356
rank: 40
children: []
blocking: [1361]
created: "2026-12-20T00:33:35Z"
updated: "2026-12-20T00:34:50Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1359]
last-branch: "planning"
---

# Local 4 · Bind local receipts to the actual check and result

Record what the trusted local runner executed against the selected snapshot.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours. Requires #1359.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Predeclare allowed operations and pin command, executable, environment policy, inputs and expected outcome before execution.
- [ ] Reject changed commands, matching stdout from another executable, failure, missing trust material, edited evidence and replay.
- [ ] Document local trust limits and demonstrate why a receipt never authorizes delivery.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
