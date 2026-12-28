---
{
  "blocked-by": [
    45,
    77,
    233
  ],
  "blocking": [
    241,
    513
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/2026-12-10-provider-clock.json",
    "draft.md",
    "plan/2026-12-09-jit-acceptance.json",
    "plan/2026-12-09-jit.md",
    "plan/2026-12-09-test-candidate.json",
    "plan/pr-1129-initial-core.json",
    "plan/pr-1129-initial-verifier.json",
    "plan/pr-1129-premerge-readback.json",
    "plan/pr-1129-reviewed-verifier.json",
    "plan/reviews/2026-12-09-initial-jit-findings.json",
    "plan/reviews/2026-12-09-initial-jit-findings.md",
    "plan/reviews/2026-12-09-jit-review.md",
    "plan/reviews/pr-1129-initial-sar.json",
    "plan/reviews/pr-1129-initial-sar.md",
    "retro/2026-12-10-511-agent-cost.md",
    "retro/2026-12-10-511-closeout-readback.json",
    "retro/2026-12-10-511-implementer-retrospective.md",
    "retro/pr-1129-verified-landing.json"
  ],
  "id": 511,
  "issue": "https://github.com/kburson/aitm/issues/511",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/511/events.jsonl#L1",
  "parent": 489,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C99] Target-tip CI refresh and review equivalence",
  "trips": []
}
---

# [Core C99] Target-tip CI refresh and review equivalence

[Issue](https://github.com/kburson/aitm/issues/511)

**GitHub issue:** [#511](https://github.com/kburson/aitm/issues/511)

## Current scope and parent

Parent: #489. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/verification/review_equivalence.py` · `compare_review_scope(previous, candidate) -> EquivalenceResult`. `tests/integration/test_c99.py` proves a same-target advance may retain review on positive exact reviewed inputs and diff equivalence only, requires new CI, and records old admission invalidation. Source or target changes require fresh XPR.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #45, #77, #233.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C99**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #1129](https://github.com/kburson/aitm/pull/1129) landed the independently accepted C99 tree on the EP20 integration branch. [Implementer sign-off](retro/2026-12-10-511-implementer-retrospective.md) · [Agent Cost](retro/2026-12-10-511-agent-cost.md) · [Verified landing](retro/pr-1129-verified-landing.json) · [GitHub closure and Project Done readback](retro/2026-12-10-511-closeout-readback.json).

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

