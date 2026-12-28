---
{
  "blocked-by": [
    86,
    88,
    89
  ],
  "blocking": [
    91
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.0,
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
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 90,
  "issue": "https://github.com/kburson/aitm/issues/90",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U06] Pricing and quota availability",
  "trips": []
}
---

# [Usage U06] Pricing and quota availability

[Issue](https://github.com/kburson/aitm/issues/90)

[GitHub issue](https://github.com/kburson/aitm/issues/90) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#86](../86/story.md), [#88](../88/story.md), [#89](../89/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{pricing,accounting}.py`, `src/aitm_usage/rates/2026-11-09.json`, `tests/test_accounting.py`.

**Contract** `price(usage: UsageObservation, rates: RateCard) -> PriceResult` and `quota_snapshot(raw: QuotaEvidence) -> AccountObservation`, and `account_observations(batch: AdapterResult, rates: RateCard) -> LedgerBatch`. Use Decimal, versioned public rate references and explicit currency. Support the standard rates evidenced in #73 with applicable context and cache classes. Unsupported modes, tiers, models or incomplete category evidence return an Unknown price. Keep actual spend Unknown absent attributable billing. AccountObservation includes a pseudonymous account key, bucket, reset window, source, timestamp and observed precision. V1 records retained inline or structured observations. Additional active sampling is later work.

- [ ] Write `test_standard_rates_and_account_only_evidence` from sanitized #73 vectors. Verify cached input subtraction, supported long-context treatment and Claude cache-write TTL, with reasoning counted once. Check that unknown rates leave tokens visible, a changing same-window quota fixture leaves per-agent burn Unknown, and absent billing evidence remains Unknown.
- [ ] Run `test_accounting.py` to show failure, implement independent price, quota and spend records, then pass leaf verification.

## Accepted amendment

[Revised implementation plan](../83/plan/usage-capture-replan.md). Extend types.py with AccountObservation and independent price and spend records and their static codecs. Interpret the shared QuotaEvidence envelope from U01. Verify write and recovery without raw account handles.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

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
    "agent_hours": 3.0,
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

