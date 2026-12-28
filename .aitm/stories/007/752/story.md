---
{
  "blocked-by": [
    652
  ],
  "blocking": [
    664,
    694,
    786
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 752,
  "issue": "https://github.com/kburson/aitm/issues/752",
  "kind": "story",
  "origin": ".aitm/stories/007/752/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 prerequisite] Bring the installed Windows effort witness within the Git process budget",
  "trips": []
}
---

# [External adapters C04 prerequisite] Bring the installed Windows effort witness within the Git process budget

[Issue](https://github.com/kburson/aitm/issues/752)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/752)

Part of #642 and its accepted external-interface contract. The installed Windows/NTFS witness in #664 proved exact redirected bytes on Git 2.56.1.windows.1, and recorded 21 Git starts with zero descendants. The accepted budget is fewer than 10 starts per witness within a host and version lane.

**Interface** · Usage pinned Git reads exercised by the installed Windows effort command
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #652, plus the already landed F08 runtime and witness from #748
**Blocks** · #664 completion and #694 aggregate qualification

- [ ] Reduce actual Git work in the production pinned-read adapter. Preserve exact immutable bytes, path and parent modes, object size limits, offline operation, and unaffected callers.
- [ ] Keep the installed NTFS witness's existing report build/open assertions and native failure checks. Count invocation, setup, teardown and all Git descendants together. Require fewer than 10 Git starts for the complete witness.
- [ ] Preserve or name exact fake-backed successors for product-policy assertions. Run focused adapter validation, exact candidate Windows and signed CI, and verify on landed trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:14:48Z` and the exact landed tree.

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

