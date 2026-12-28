---
{
  "blocked-by": [
    20,
    22
  ],
  "blocking": [
    476,
    477,
    478,
    479,
    480,
    481,
    482,
    483,
    485,
    486,
    487,
    488
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-500.json",
    "draft.md",
    "plan/2026-11-27-composed-installed-proof-r2.md",
    "plan/2026-11-27-composed-installed-proof.md",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-27-pr-565-594979cb-source-sar.md",
    "plan/2026-11-27-pr-565-594979cb-verification.json",
    "plan/2026-11-27-pr-565-594979cb-verification.md",
    "plan/2026-11-27-pr-566-ef090350-source-sar.md",
    "plan/2026-11-27-pr-566-ef090350-verification.json",
    "plan/2026-11-27-pr-566-ef090350-verification.md",
    "plan/2026-11-27-pr-566-integration-correction.md",
    "retro/2026-11-27-delivery.md",
    "retro/2026-11-27-leaf-landing.md",
    "retro/2026-11-27-pr-566-correction-landing.md"
  ],
  "id": 500,
  "issue": "https://github.com/kburson/aitm/issues/500",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/500/events.jsonl#L1",
  "parent": 475,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C104] Integrate installed setup and binding on trunk",
  "trips": []
}
---

# [Core C104] Integrate installed setup and binding on trunk

[Issue](https://github.com/kburson/aitm/issues/500)

**GitHub issue:** [#500](https://github.com/kburson/aitm/issues/500)

## Current scope and parent

Parent: #475. Core coordination: #2. State: Ready for Planning.

Integration owner for installation and binding. Run #20/#21/#22 installed proofs against the exact composed tree. Review and land the installation slice on trunk with verified source mapping.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #19, #20, #21, #22, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 2 implementation agent-hours including verification and review. **Blocked by:** #20, #22.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **2 agent-hours**. Design accepted for this manual workflow through issue #475 with scope entry **C104**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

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

