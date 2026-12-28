---
{
  "blocked-by": [
    1441
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/1442-cleanup-20261224-1442.json",
    "design/c1.md",
    "plan/c1-evidence.md",
    "plan/changes.md",
    "plan/delivery-checklist.md",
    "plan/delta.csv",
    "plan/references.csv",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1442,
  "issue": "https://github.com/kburson/aitm/issues/1442",
  "kind": "story",
  "origin": ".aitm/stories/014/1442/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Cleanup 3/3] Implement and verify approved AITM cleanup changes",
  "trips": []
}
---

# [Cleanup 3/3] Implement and verify approved AITM cleanup changes

[Issue](https://github.com/kburson/aitm/issues/1442)

Parent #1 · Phase 3 of 3 · #1441 completed

**C1 only.** [Design](design/c1.md) · [Patch plan](plan/changes.md) · [Review record](plan/delivery-checklist.md). Delivered via [PR #1444](https://github.com/kburson/aitm/pull/1444) after Grok 4.7 High and Claude Opus 5.5 High accepted the final tree. [Sign-off](retro/close.md) · [Agent Cost](retro/cost.md).

[Shared implementation plan and verification matrix](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1440/plan/cleanup.md)

## User story

As the owner, I want smaller, clearer implementations without losing working commands, evidence, recovery guarantees or authorization boundaries.

## Implementation

- [x] Start only from an independently accepted audit. Freeze the authorized subset in plan/changes.md with audit hash, candidate IDs, exact path and symbol allowlist, dependency order, owner approvals and rollback instructions. Refresh callers and tests for any drift. Split oversized work into separately reviewed delivery units before execution. Do not create speculative implementation children now.
- [x] Require a candidate-specific reviewed design and executable patch plan before editing. Pin baseline and candidate environments. Write isolated characterization tests first, including negative controls that fail under a deliberately wrong fake. For a defect demonstrate a failing regression before fixing it. Capture fixtures, schemas, CLI text and exit codes, imports, receipts, ordering, errors, side effects and performance measurements where the proposal makes a performance claim.
- [x] **Clarify or consolidate.** For approved equivalents choose one existing owner of the common behavior. Move one caller at a time behind compatible boundaries. Preserve distinct policy checks, data types, failure semantics and public entry points. Compare old and new results on identical fixtures. Remove a redundant private implementation only after verifying all callers migrated and its retirement was approved.
- **Quarantine.** Inapplicable to C1. Require explicit isolation approval and a documented support or retirement decision. Exclude the isolated code from runtime discovery and shipped artifacts only where the contract permits. Record reason, restoration path, owner, expiry review and compatibility handling. Verify wheel contents, imports, supported tests and clean startup without any test-only runtime bypass.
- **Retire.** Inapplicable to C1. Require positive evidence the contract ended, consumer migration, owner signoff, any required deprecation period and a reviewed list of removed symbols. Remove references and obsolete packaging declarations in dependency order. Retain behavioral tests for surviving contracts and document any intentionally retired tests. Never erase history or rewrite signed records.
- [x] Use one reversible commit per independent slice. Run the shared matrix on baseline and candidate, compare normalized outputs and record permitted differences only. Reject unexpected file edits, lost checks, schema drift, increased authority or changed failure behavior. Obtain independent review of the exact candidate, authenticated CI and trusted verification before merge. Recheck merged artifacts, evidence and consumers after merge.
- **Contingency rehearsed.** On regression stop dependent work. Revert affected commits in reverse dependency order through the reviewed change process. Restore the prior approved artifacts and rerun the failed checks and shared matrix. Record the incident and reopen the disposition. Never reset shared history. If persisted data would require an irreversible migration, defer the candidate to a separately authorized migration plan.

## Acceptance criteria

- [x] Every implemented change maps to a signed-off candidate, exact diff, before/after evidence, independent reviews, green required checks, merged revision and tested recovery path. No new live authority, package breakage outside approved retirements or weakening of recovery.
- [x] Reconcile all candidates as delivered, rejected or deferred with reasons. Refresh affected documentation and inventory. If none qualifies, present an evidence-only outcome for owner disposition. Leave implementation blocked until that decision and never claim a code change was delivered.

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

