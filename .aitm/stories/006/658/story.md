---
{
  "blocked-by": [
    647
  ],
  "blocking": [
    659,
    660,
    662,
    664,
    763,
    764
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 658,
  "issue": "https://github.com/kburson/aitm/issues/658",
  "kind": "story",
  "origin": ".aitm/stories/006/658/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F01] Put Core workspace reads and writes behind a filesystem port",
  "trips": []
}
---

# [External adapters F01] Put Core workspace reads and writes behind a filesystem port

[Issue](https://github.com/kburson/aitm/issues/658)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/658)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Select a filesystem implementation for confined reads, create-only publication and atomic replacement without exposing raw descriptors to workflow code.

Primary locations: packages/aitm-core/src/aitm_core/store/workspace.py, packages/aitm-core/src/aitm_core/store/sync.py.

## Acceptance

- [ ] Test final and parent symlink refusal, concurrent destination preservation and expected bytes on supported hosts.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:51:29Z` and the exact landed tree.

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

