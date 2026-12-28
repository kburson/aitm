---
schema: "aitm.story/v0"
id: 1359
title: "Local 3 · Keep private evidence separate and safe to replay"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1359"
parent: 1356
rank: 30
children: []
blocking: [1360]
created: "2026-12-20T00:33:34Z"
updated: "2026-12-20T15:34:58Z"
estimate: {"agent-hours": 3, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1358]
last-branch: "planning"
---

# Local 3 · Keep private evidence separate and safe to replay

Give a local check a durable attempt identity without creating workflow state.

Owner approved the revised #1356 plan and #1359 pickup after #1358 passed. P2 · 3 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Use a private versioned store outside Git. Require an injected temporary root for every test. Prove tests cannot resolve the operator’s journal or enrollment.
- [x] Claim repository, issue, project, cycle and check once. Concurrent or interrupted reservations must never silently rerun. Hold uncertain attempts, conflicting payloads, lost history and receipts copied to another cycle.
- [x] Return replay for an identical completed check without a second launch or credit. Preserve the original result, including failure. Verification is read-only.
- [x] Keep receipts private and preserve unknown cost and partial Actual. No automatic synchronization or credit.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1366](https://github.com/kburson/aitm/pull/1366) at b765f986536433d66083cbbf339ed52d9ee975a9. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1359/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. No live enrollment. Missing history and uncertain attempts remain held. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · a80f8891d | 8,832 | 19,172 | 17,400 | 0.0500344 | Unknown |

Codex usage cannot be attributed separately. No inferred total.
