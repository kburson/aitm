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
updated: "2026-12-20T05:00:35Z"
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

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [ ] Predeclare allowed operations and pin command, executable, environment policy, inputs and expected outcome before execution.
- [ ] Separate the runner from the reader’s HOME and authentication. Use a credential-free test environment. Reject substitute commands even with identical output, wrong challenges, changed inputs, missing trust material and copied receipts.
- [ ] Store failure as failure. On same-cycle retry consult #1359 before launch and return replay without a second execution or credit. A deliberate new cycle requires a new challenge and execution.
- [ ] Document local trust limits and demonstrate why a receipt never authorizes delivery.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
