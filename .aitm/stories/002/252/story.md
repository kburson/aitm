---
{
  "blocked-by": [
    248,
    251
  ],
  "blocking": [
    256,
    257,
    259
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-13-delivery.md"
  ],
  "id": 252,
  "issue": "https://github.com/kburson/aitm/issues/252",
  "kind": "story",
  "origin": ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md",
  "parent": 247,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M6 V05] Show timing, Cost and evidence coverage in the local viewer",
  "trips": []
}
---

# [M6 V05] Show timing, Cost and evidence coverage in the local viewer

[Issue](https://github.com/kburson/aitm/issues/252)

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #252](https://github.com/kburson/aitm/issues/252) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v05-252)

Proposed implementation estimate **3.75 agent-hours**. Internal predecessors: #248, #251.

The UI can be qualified with safe fixtures and unavailable states. Live timing and Cost are qualified by V11 and V12.

## Original acceptance criteria

- Present Actual, elapsed, owner wait, working wall time, direct/descendant totals and Cost with independent value, coverage, reason, basis and source/verification times.
- Consume V02's versioned preview JSON schema, controlled reason-code and precedence table, and the pinned #139 before/after and synthetic fixtures as compatibility inputs. The product view is a separate Core-backed contract. Define a deterministic mapping from the supported preview schema for shared values, coverage, reasons and evidence times. Reject unsupported versions or lossy mappings. Use the mapped preview fixtures as regressions; keep the legacy reader and bundle off the production runtime path.
- Own the versioned approved metric view over the released Core export. Produce the same pinned metric payload for the local viewer, hosted build and M2 readback comparison, with independent timing and usage watermarks. Preserve the preview semantics without introducing a second timing or pricing fold. Show Unknown, supported Partial and verified zero, and label pricing basis.
- Prove parallel actors, in-turn tools, scope changes, missing usage, stale evidence and exact estimate scope. Keep Partial or Unknown outside calibration. If the view contract and UI exceed four hours at JIT, split them and review the dependency change before pickup.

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

