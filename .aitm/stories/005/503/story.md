---
{
  "blocked-by": [
    14,
    498
  ],
  "blocking": [
    37,
    65,
    80,
    504,
    509
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-503.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-585-branch-gates.json",
    "plan/2026-11-28-pr-585-delivery.json",
    "plan/2026-11-28-pr-585-hosted.json",
    "plan/2026-11-28-pr-585-native-link.json",
    "plan/2026-11-28-pr-585-premerge-verifier.json",
    "plan/2026-11-28-pr-585-readiness.json",
    "plan/2026-11-28-pr-585-source-sar.json",
    "plan/2026-11-28-pr-585-source-sar.md",
    "plan/2026-11-28-pr-585-verification.md",
    "plan/2026-11-28-pr-585-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 503,
  "issue": "https://github.com/kburson/aitm/issues/503",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/503/events.jsonl#L1",
  "parent": 479,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C91] Typed obligation placement and structural validation",
  "trips": []
}
---

# [Core C91] Typed obligation placement and structural validation

[Issue](https://github.com/kburson/aitm/issues/503)

**GitHub issue:** [#503](https://github.com/kburson/aitm/issues/503)

## Current scope and parent

Parent: #479. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/obligations.py` · `validate_profile(profile, registry, contract) -> ProfileValidation`. `tests/unit/test_c91.py` rejects a bypass of attempt start, exact candidate, terminal finalization, or required slot type in either mode. Explicit typed terminal and recovery destinations resolve even when labels change.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #14, #498.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #479 with scope entry **C91**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #585](https://github.com/kburson/aitm/pull/585).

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

