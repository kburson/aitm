---
{
  "blocked-by": [
    661,
    666
  ],
  "blocking": [
    695,
    783,
    784
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 769,
  "issue": "https://github.com/kburson/aitm/issues/769",
  "kind": "story",
  "origin": ".aitm/stories/007/769/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 follow-up] Route Usage scope receipt custody through the filesystem adapter",
  "trips": []
}
---

# [External adapters F09 follow-up] Route Usage scope receipt custody through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/769)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/769)

Part of #642. C05 source reconciliation identified remaining raw filesystem operations in Usage `scopes.py` after the private-host and atomic-publication deliveries.

**Interface** · Usage scope command and receipt filesystem
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661 host filesystem and #666 atomic publication
**Blocks** · #695 topology reconciliation

- [ ] Put the scoped pinned-directory read, stage, publication, receipt removal and enumeration in `scopes.py` behind the selected private filesystem adapter. Keep command admission, byte validation, ordering and acknowledgments as application decisions. Preserve exact prior receipt bytes, link/mode checks, conflict and replay behavior, interrupted staging, and ownership of unrelated files.
- [ ] Reuse native atomic publication evidence where equivalent. Add one focused actual filesystem contract only for a materially uncovered scope receipt guarantee. Preserve credentialless policy successors for exact bytes, stale and competing publication, and cleanup.
- [ ] Retire exact owned guard rows and run focused, signed candidate and landed trunk checks.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:31:43Z` and the exact landed tree.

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

