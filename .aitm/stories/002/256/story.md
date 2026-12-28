---
{
  "blocked-by": [
    252,
    253,
    254,
    255
  ],
  "blocking": [
    258
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-13-delivery.md"
  ],
  "id": 256,
  "issue": "https://github.com/kburson/aitm/issues/256",
  "kind": "story",
  "origin": ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md",
  "parent": 247,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M6 V09] Qualify the private viewer in CI with synthetic data",
  "trips": []
}
---

# [M6 V09] Qualify the private viewer in CI with synthetic data

[Issue](https://github.com/kburson/aitm/issues/256)

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #256](https://github.com/kburson/aitm/issues/256) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v09-256)

Proposed implementation estimate **3.75 agent-hours**. Internal predecessors: #252, #253, #254, #255.

Use an explicitly authorized synthetic route at JIT. No real-data destination or hosted issue-link claim.

## Original acceptance criteria

- Build the complete static viewer from a pinned safe fixture. Select and qualify a default-branch manual dispatch; evaluate recurring refresh as a separate behavior using measured latency and a declared freshness target.
- Verify that a failed, superseded or stale build retains the last valid artifact. Prove origin, manifest, browser digest, pin, visibility profile and anonymous-access behavior on the authorized synthetic route.
- Keep workflow code on trunk and distinguish viewer refresh from the separate every-push planning audit.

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

