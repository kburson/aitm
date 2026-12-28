---
{
  "blocked-by": [
    86,
    90
  ],
  "blocking": [
    92
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.5,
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
  "id": 91,
  "issue": "https://github.com/kburson/aitm/issues/91",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U07] As-of export and C44 compatibility proof",
  "trips": []
}
---

# [Usage U07] As-of export and C44 compatibility proof

[Issue](https://github.com/kburson/aitm/issues/91)

[GitHub issue](https://github.com/kburson/aitm/issues/91) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#86](../86/story.md), [#90](../90/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{export,cli}.py`, `tests/test_export.py`, `tests/fixtures/receiver.py`.

**Contract** `export_as_of(view: LedgerView, rate_card: RateCard, destination: Path) -> ExportReceipt`. Snapshot a fixed ledger sequence. Produce deterministic UTF-8 JSONL and manifest with schema, project, cutoff and digest. Export stable pseudonymous source keys, observation revisions, explicit scope revision references, availability, and the immutable rate-card identifier and pricing basis using an allowlist. Do not include local paths, raw handles, key material or provider content. Receiver fixture models the C44 `ingest_usage(source, payload)` seam. Persist per-key accepted payload digests, pending and reconciliation dispositions and the watermark in a temporary SQLite receiver.

- [ ] Write `test_replay_cutoff_and_pending_finalization` with interrupted import, a withheld partial later finalized after restarting a fresh receiver from its durable watermark, a scope or pricing revision after acceptance, and a conflicting payload. Assert accepted identical retries are idempotent, pending keys survive advancing watermarks, corrections queue, and conflicts preserve prior acceptance. Verify identical fixed-cutoff exports after late ledger changes and a changed versioned price basis yields a distinct manifest. Feed a valid export source and canary-bearing malformed inputs, then check both JSONL and manifest for private material.
- [ ] Run `test_export.py` to show failure, implement deterministic export and the compatibility fixture, then pass leaf verification. Actual Core adapter adoption is a later reviewed integration.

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
    "agent_hours": 3.5,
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

