---
{
  "blocked-by": [
    87
  ],
  "blocking": [
    90
  ],
  "children": [],
  "estimate": {
    "agent_hours": 4.0,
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
    "plan/desktop-marker-jit.md",
    "plan/desktop-marker-pickup-review.md",
    "plan/desktop-marker-source-review.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 88,
  "issue": "https://github.com/kburson/aitm/issues/88",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U04] Codex cumulative usage adapter",
  "trips": []
}
---

# [Usage U04] Codex cumulative usage adapter

[Issue](https://github.com/kburson/aitm/issues/88)

[GitHub issue](https://github.com/kburson/aitm/issues/88) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#87](../87/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/sources/codex.py`, `tests/test_codex.py`, `tests/fixtures/codex/usage.jsonl`.

**Contract** `read_codex(batch: FrameBatch, state: CodexState, eligibility: Eligibility) -> AdapterResult`. Feed session metadata, turn context and token counters into the common observation format. Link scope boundaries to proven source order. Qualify a new epoch only with verified origin evidence. Priceable request usage needs a consistent delta and category relationship.

- [ ] Write `test_codex_deltas_exclusion_and_epochs` with a known-zero first request, pre-cutoff baseline, in-flight ambiguous request, repeated total, eligible→excluded→eligible, real reset reusing old totals, truncated start, conflicting key and unknown aggregate span. Assert exact known-category counts, separate gaps and no excluded usage spillover. Replay from the same logical archive without inflation. Restart a fresh process after an excluded segment and use the transactionally retained provider checkpoint to continue without spillover. Exercise model and effort change, a retried or errored request, an independently identified subprocess and one quota observation with reset metadata. Missing durable evidence is a gap.
- [ ] Run `test_codex.py` to show failure, implement the adapter using allowlisted field reads, then pass leaf verification.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

[Accounting integration resume evidence](plan/accounting-integration-jit.md).

[Accounting integration stage evidence](plan/accounting-integration-source-review.md).

[Desktop carrier supplemental JIT](plan/desktop-marker-jit.md) · [Independent pickup review](plan/desktop-marker-pickup-review.md). Prior exact source acceptance remains retained.

[Desktop carrier exact independent acceptance](plan/desktop-marker-source-review.md). The original and accounting source reviews remain retained.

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
    "agent_hours": 4.0,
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

