---
{
  "blocked-by": [],
  "blocking": [
    248
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-13-delivery.md"
  ],
  "id": 249,
  "issue": "https://github.com/kburson/aitm/issues/249",
  "kind": "story",
  "origin": ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md",
  "parent": 247,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M6 V01] Build the pinned read-only preview data",
  "trips": []
}
---

# [M6 V01] Build the pinned read-only preview data

[Issue](https://github.com/kburson/aitm/issues/249)

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #249](https://github.com/kburson/aitm/issues/249) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v01-249)

Proposed implementation estimate **3 agent-hours**. Internal predecessors: None within M6.

Formal M6 after M1 release #72. An early bootstrap requires separately recorded sequencing authorization at pickup.

## Original acceptance criteria

- Rebuild from the exact Git planning pin and cutoff with the shipped reader. Verify snapshot and validation bytes and produce a versioned allowlisted view with source and build provenance.
- Map Unknown, Partial, verified zero, empty reasons, and source admission. Enforce visibility profile, approved values, restricted descendant rollups, and pricing basis. Record evidence through separately from last verified.
- Trust only pinned operator verification blobs bound to the exact metric, scope and digest. Reproduce the single #139 1,208 ms contribution and exact Actual and working wall verification timestamps. Preserve each source value, coverage, reason and evidence-through time, and leave last verified null without matching verification. Report #209 only in the input audit. Reject forged, transplanted or future evidence.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.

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

