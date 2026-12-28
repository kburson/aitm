---
{
  "blocked-by": [
    85
  ],
  "blocking": [
    90,
    91
  ],
  "children": [],
  "estimate": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "design/design.md",
    "draft.md",
    "plan/accounting-integration-jit.md",
    "plan/accounting-integration-source-review.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "plan/recovery-jit.md",
    "plan/recovery-pickup-review.md",
    "plan/recovery-plan.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 86,
  "issue": "https://github.com/kburson/aitm/issues/86",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U13] Draft aliases, ancestry and direct/inclusive rollups",
  "trips": []
}
---

# [Usage U13] Draft aliases, ancestry and direct/inclusive rollups

[Issue](https://github.com/kburson/aitm/issues/86)

[GitHub issue](https://github.com/kburson/aitm/issues/86) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#85](../85/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{rollup,cli}.py`, `tests/test_rollup.py`.

**Contract** `rollup(root: ItemKey, view: LedgerView) -> UsageRollup`. Queue alias and parent commands through U02's inbox. Preserve revisions of ancestry and graduation aliases and compute inclusive totals from distinct canonical descendants. Represent known Decimal price and a separate Unknown count.

- [ ] Write `test_graduation_and_inclusive_rollup` with an epic, two children, an alias from draft to issue, epic batch usage and per-child usage. Assert each observation contributes once, previous as-of results remain intact and cycles or contradictory aliases are refused. Exercise real CLI publication of alias and parent commands. Use price fixtures until U06 supplies accounting.
- [ ] Run `test_rollup.py` to show failure, implement the rollup and alias/ancestry commands, then pass leaf verification.

## Accepted amendment

[Revised implementation plan](../83/plan/usage-capture-replan.md). Extend types.py with typed draft alias and ancestry records and their static codecs. Edit only the corresponding command dispatch cases in scopes.py and use the existing revision store. Prove sequence-specific rollup, corrections and cycle refusal after restart.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Accepted relationship admission amendment](../83/plan/usage-capture-relationship-replan.md). Source candidate `544844a190dc86a92d3db565e73b383125651da5` is preserved in the #86 worktree.

## Repair pickup

[Plan](plan/recovery-plan.md) · [JIT](plan/recovery-jit.md) · [Independent acceptance](plan/recovery-pickup-review.md). Resume in the preserved source worktree.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

[Accounting integration resume evidence](plan/accounting-integration-jit.md).

[Accounting integration stage evidence](plan/accounting-integration-source-review.md).

Protected source and project Mac activation verified. [Qualified activation receipt](../83/attachments/activation-receipt.json) SHA-256 `9ec31a4f320a6a36eed2bde0970697444db5bdf6cff4eefbef80c75a7b4d5062`. The production service and ledger remain active.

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
{
  "decomposition": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  }
}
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

