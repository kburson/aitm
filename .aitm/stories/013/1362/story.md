---
schema: "aitm.story/v0"
id: 1362
title: "Local 6 · Rehearse the installed workflow on #1239 and hand off"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1362"
parent: 1356
rank: 60
children: []
blocking: []
created: "2026-12-20T00:33:36Z"
updated: "2026-12-21T02:50:51Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1361]
last-branch: "planning"
---

# Local 6 · Rehearse the installed workflow on #1239 and hand off

Qualify identity and baseline unit evidence for #1239 from a fresh installation. This is a tooling rehearsal only.

Owner approved the revised #1356 plan and #1362 pickup after #1361 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Use the guide alone to verify build provenance, the installed read session, exact acknowledged discrepancies, identity, links and the baseline Core unit result. A unit pass alone is insufficient.
- [x] Demonstrate one attempt per check, restart verification, no duplicate execution, stale holds, conflict handling, isolation and recovery on disposable copies.
- [x] Compare before and after GitHub, Project 24 and planning evidence for #1, #1239 and #1240. Prove no duplicate lifecycle, lost history or changed refs.
- [x] Archive a sanitized qualification note with every gate, teardown and limitations. Leave #1239 open for its separate export contract, implementation, D2 and Viewer handoff.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1370](https://github.com/kburson/aitm/pull/1370) at 166e2da726cc899d997c1f3605a981ba9173c47b. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1362/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Private baseline only. #1239 remains open for separate authorization.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · 594fac146 | 1,152 | 26,122 | 11,621 | 0.04166564 | Unknown |
| Grok 4.7 · 594fac146 SAR follow-up | 8,832 | 14,638 | 1,560 | 0.01463768 | Unknown |
| Grok 4.7 · ced23662f | 8,832 | 16,947 | 3,178 | 0.01950852 | Unknown |

Codex usage cannot be attributed separately. No inferred total.
