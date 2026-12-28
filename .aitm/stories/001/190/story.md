---
{
  "blocked-by": [
    188,
    189
  ],
  "blocking": [
    191,
    192
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.0,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "M",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/checkpoint-3ab48d481ac50b7a81fc1f1b-190.json",
    "attachments/timing/checkpoint-4a2fdb2726ffe97895c1b292-190.json",
    "attachments/timing/checkpoint-f9251b1e5d3ab5cc6b36799f-190.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-2.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "retro/2026-11-10-implementer-signoff.md"
  ],
  "id": 190,
  "issue": "https://github.com/kburson/aitm/issues/190",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A05] Publish a reproducible local snapshot",
  "trips": []
}
---

# [#181 A05] Publish a reproducible local snapshot

[Issue](https://github.com/kburson/aitm/issues/190)

[GitHub issue #190](https://github.com/kburson/aitm/issues/190) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L82)

Required predecessors #188, #189. The proposed estimate is 3 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A05. Publish a reproducible local snapshot

- [ ] Test `test_rebuild_seed_snapshot_byte_for_byte` through the real command. Two clean readers with identical Git object, as-of and usage selector emit byte-identical normalized JSON. Compare all ten Actual values at the historical parity pin with the existing receipt and the #111 elapsed scopes with planning events. Assert estimate scope and basis, progress, coverage, links, direct versus child rollups and timing/usage watermarks. Incomplete or absent cost stays Unknown.
- [ ] Run red. Implement `build_snapshot` and the documented command. Emit `snapshot.json` and a deterministic `validation.json` in the chosen local directory outside the tracked checkout. Serialize sorted object keys, UTF-8, compact separators and a trailing newline. Use stable row ordering, integer milliseconds and exact decimal USD strings. Resolve output paths physically and reject paths in any Git worktree, including symlink escapes into one. Test bad pins and output aliases. Replace each output atomically. Bind the validation report to the snapshot digest so interrupted output cannot masquerade as the matching report. Keep inputs fixed across rerun and fail closed on a bad pin.
- [ ] Run green and record the source commit, command, output digests and seed parity. Use this as the same input for A06 and B01.

## Delivery evidence

[Reviewed pickup](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

Verified source `5cc77ab5f66e98d9d2777d7816f662e71a8804e9` landed on trunk. GitHub Closed Completed and AITM-PY Done were verified.

[Source PR](https://github.com/kburson/aitm/pull/219) · [Signed CI](plan/hosted-verification-2.json) · [Source review](plan/post-ci-source-review.md) · [Implementing-agent sign-off](retro/2026-11-10-implementer-signoff.md)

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
  "refine": {
    "agent_hours": 3.0,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "M",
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

