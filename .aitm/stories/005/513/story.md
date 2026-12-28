---
{
  "blocked-by": [
    242,
    506,
    507,
    508,
    509,
    511,
    1136
  ],
  "blocking": [
    514
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep21-clock.json",
    "draft.md",
    "plan/2026-12-10-jit-acceptance.json",
    "plan/2026-12-10-jit.md",
    "plan/2026-12-10-test-admission.md",
    "plan/pr-1138-initial-core.json",
    "plan/pr-1138-initial-reviewed-verifier.json",
    "plan/pr-1138-initial-verifier.json",
    "plan/pr-1138-test-candidate.json",
    "plan/reviews/2026-12-10-jit-initial-findings.md",
    "plan/reviews/2026-12-10-jit-review.md",
    "plan/reviews/pr-1138-initial-source-acceptance.json",
    "plan/reviews/pr-1138-initial-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-delivery.md",
    "retro/ep21-verified-landing.json"
  ],
  "id": 513,
  "issue": "https://github.com/kburson/aitm/issues/513",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/513/events.jsonl#L1",
  "parent": 490,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C100] Installed configured hosted rework and closeout walk",
  "trips": []
}
---

# [Core C100] Installed configured hosted rework and closeout walk

[Issue](https://github.com/kburson/aitm/issues/513)

**GitHub issue:** [#513](https://github.com/kburson/aitm/issues/513)

## Current scope and parent

Parent: #490. Core coordination: #2. State: Ready for Planning.

`tests/integration/test_c100.py` · installed configured hosted walk with broker/provider fixtures. Drive Plan → Dev → Review → Dev → Review → Done, including lost draft acknowledgment, stale pre-push proof, pending/failed CI, retained review comments, same-target refresh, and exact merge verification.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #242, #506, #507, #508, #509, #511.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #490 with scope entry **C100**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

The installed workflow witness depends on the phase-port delivery in [#1136](https://github.com/kburson/aitm/issues/1136). [Reviewed EP21 prerequisite](../../004/490/plan/2026-12-10-phase-prerequisite.md)

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T11:30:54Z`. [PR #1138](https://github.com/kburson/aitm/pull/1138) landed on `codex/490-integration` at `7ff10939b2574a99b857e339d0ce70a608f6bbce`. The ordered parents and result tree match the independently accepted candidate. All 58 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1138-initial-core.json) · [Independent source acceptance](plan/reviews/pr-1138-initial-source-acceptance.md) · [Reviewed verifier](plan/pr-1138-initial-reviewed-verifier.json)

The non-editable installed Core witness passed locally from an empty fixture and in hosted Linux. It proves lost draft recovery, genuine pre-push and hosted CI admission, retained findings and same-attempt rework, recovered exact target refresh, one authenticated hosted target mutation, and verified authored Done through the installed CLI.

## Actual clock time

Partial Actual of 3,011.652 measured agent-seconds (0.83657000 hours). Measured activity covers attributable fixture strategy, implementation and candidate checks. Concurrent agents each contribute active time once. Explicit passive waits, independent review duration, hosted CI and unallocated coordination are excluded. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex C100 strategy and mounted fixture preparation | 1,746,816 | 148,460 | 8,765 | Unknown | Unknown |
| Codex C100 installed workflow implementation and verification | 47,375,744 | 210,756 | 63,489 | Unknown | Unknown |
| Codex C100 durable host fixture | 1,751,808 | 56,913 | 10,942 | Unknown | Unknown |
| Grok 4.7 initial JIT findings | 1,159,040 | 152,442 | 12,930 | $0.32707456 | Unknown |
| Grok 4.7 independent JIT | 2,599,552 | 85,145 | 17,951 | $0.53644248 | Unknown |
| Grok 4.7 exact source acceptance | 972,032 | 76,235 | 11,832 | $0.24122252 | Unknown |
| Shared integration and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |

Provider totals reflect the retained review receipts. Verified billed amounts are unknown.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

