---
schema: "aitm.story/v0"
id: 1361
title: "Local 5 · Recheck evidence against current authorities at use"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1361"
parent: 1356
rank: 50
children: []
blocking: [1362]
created: "2026-12-20T00:33:35Z"
updated: "2026-12-21T01:03:13Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1360]
last-branch: "planning"
---

# Local 5 · Recheck evidence against current authorities at use

Expose the local checks in Core and make the consumer refresh inputs before reporting evidence as current.

Owner approved the revised #1356 plan and #1361 pickup after #1360 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Take two new complete observations per assessment. Check prior evidence before reporting success. Reject missing authority, inconsistent heads, material changes and rewritten ancestry.
- [x] Permit a stable unrelated descendant only with all six pinned files unchanged. Even incidental #1 file edits hold. Comment-only timestamp changes do not. Test both cases.
- [x] Prove replay rechecks current authorities and cannot create evidence or grant new credit. Surface failure, stale and unavailable separately. Never transition, publish, merge or close.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1368](https://github.com/kburson/aitm/pull/1368) at 0a55b817fe7fac973e4286948d1b5db71b96cfbb. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1361/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Private CLI with synthetic authorities only. No live #1239 execution. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · fd208c808 | 8,832 | 29,370 | 16,872 | 0.05589192 | Unknown |
| Grok 4.7 · b83931e9a | 8,832 | 32,282 | 14,594 | 0.05322496 | Unknown |
| Grok 4.7 · b83931e9a XPR adjudication | 8,832 | 19,138 | 3,644 | 0.02194904 | Unknown |

Codex usage cannot be attributed separately. No inferred total.
