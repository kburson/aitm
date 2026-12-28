---
{
  "blocked-by": [
    689
  ],
  "blocking": [
    695,
    811
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 757,
  "issue": "https://github.com/kburson/aitm/issues/757",
  "kind": "story",
  "origin": ".aitm/stories/007/757/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R11 follow-up] Separate provider monitor policy from native custody proofs",
  "trips": []
}
---

# [External adapters R11 follow-up] Separate provider monitor policy from native custody proofs

[Issue](https://github.com/kburson/aitm/issues/757)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/757)

Part of #642. This is the bounded test-custody follow-up to #689. The four current tests combine native host/process or SQLite observations with AITM monitor policy.

**Interface** · Provider-monitor filesystem, process and SQLite custody
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #689 typed launch and callback slice
**Blocks** · #695 integration topology reconciliation

- [ ] Reconcile exactly `tests/test_monitor_inventory.py::test_grok_inventory_audits_active_route_and_sideband_renewal`, `tests/test_monitor_inventory.py::test_native_inventory_audits_actual_selected_route`, `tests/test_monitor_inventory.py::test_replaced_approved_root_never_reuses_a_warm_origin`, and `tests/test_monitor_qualification.py::test_unqualified_physical_custody_cannot_approve_or_read[replaced-approved-directory]` in the Usage package.
- [ ] Preserve actual process, SQLite readback and sideband custody where material. Preserve the real raced membership and replaced inode, swapped approved/control directories, and unchanged SQLite cursor/rows. Keep each retained native witness focused on its production adapter.
- [ ] Move route selection, eligibility counts, TTL/identity decisions and refusal policy to named fake-backed successors. Preserve category and material evidence until the exact replacements pass. Run credentialless local/native and exact hosted evidence by lane. Live provider qualification still requires its separately approved isolation.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:13:10Z` and the exact landed tree.

<details><summary>State history</summary>

```json
[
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

