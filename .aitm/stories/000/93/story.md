---
{
  "blocked-by": [
    92
  ],
  "blocking": [
    94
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
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 93,
  "issue": "https://github.com/kburson/aitm/issues/93",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U12] Integrated restart, enrollment and privacy proof",
  "trips": []
}
---

# [Usage U12] Integrated restart, enrollment and privacy proof

[Issue](https://github.com/kburson/aitm/issues/93)

[GitHub issue](https://github.com/kburson/aitm/issues/93) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#92](../92/story.md)

## Accepted parent decomposition

**Files** `tests/test_service_process.py`, `tests/fixtures/service/`, and `src/aitm_usage/service.py` for the controlled test seam and any integration repair. U08 owns the preceding service changes.

**Contract** Drive the U08 commands against real temporary SQLite state and both adapters in a separate OS process. Control the failure point without weakening the normal write lease. Preserve end-to-end coverage evidence.

- [ ] Write `test_real_service_crash_enrollment_and_private_state`. Prove the unbound approved-root reviewer produces no usage, a proven queued marker admits exactly the eligible segment, and surrounding unrelated segments remain excluded. Exercise both marker arrival orders and the first child request. Kill the service with SIGKILL once between scans and once after an append inside an uncommitted batch. Start a fresh process and assert lock release, rollback and exactly-once catch-up.
- [ ] In the same test use valid and malformed provider records and marker commands with canary values. Establish durable valid writes and scan every byte of private state, including SQLite and WAL or journals, logs, cursor and rejected or inbox files. Inspect status JSON and export JSONL and manifest. Exclude only the known private pseudonym key from the byte scan. U09 extends the scan to the backup bundle.
- [ ] Run `test_service_process.py` to show failure, add the controlled process proof and required integration fixes, then pass leaf verification.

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

