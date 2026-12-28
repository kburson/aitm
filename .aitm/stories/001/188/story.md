---
{
  "blocked-by": [
    187
  ],
  "blocking": [
    190
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.75,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "M",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/checkpoint-7476405cda9cd7019f0a80ad-188.json",
    "attachments/timing/checkpoint-9e47ea59e84a6c4f638ee2e2-188.json",
    "attachments/timing/checkpoint-c20bff73d39ca7277ac095ba-188.json",
    "attachments/timing/checkpoint-d8b52581f6a9b2f8a4677a59-188.json",
    "attachments/timing/checkpoint-dddd6d12e265e0c350fb7967-188.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-2.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/jit-review-v1.md",
    "plan/reviews/jit-v1.md",
    "retro/2026-11-10-implementer-signoff.md"
  ],
  "id": 188,
  "issue": "https://github.com/kburson/aitm/issues/188",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A03] Compute workflow timing and epic totals",
  "trips": []
}
---

# [#181 A03] Compute workflow timing and epic totals

[Issue](https://github.com/kburson/aitm/issues/188)

[GitHub issue #188](https://github.com/kburson/aitm/issues/188) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L70)

Required predecessors #187. The proposed estimate is 3.75 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A03. Compute workflow timing and epic totals

- [ ] Test `test_parallel_wait_and_elapsed_scopes`. The accepted fixture gives 2h45m elapsed, 2h15m working wall time and 3.25 agent-hours. Overlap the same actor's turn and tool interval. Overlap two documented owner waits while another actor works. Exercise pending wait watermark, missing response, missing elapsed start and age. An implementation-only estimate mismatched with all-phase Actual and all partial records stay out of calibration. Verify #111 implementation-delivery elapsed is 774,000 ms with all-phase Unknown.
- [ ] Run red. Implement `project_timing`. Union qualified turn/tool evidence for each actor, subtract evidenced exclusion intervals for that actor, and sum actors. Union owner wait on the calendar and bound pending observations by the positive evidence watermark and as-of. Derive elapsed from the selected boundary pair and use age for supported open intervals. Consume the A01 parent graph and walk distinct descendants once. Treat graph gaps as incomplete coverage. Keep raw integer milliseconds, phase/role evidence and independent watermarks.
- [ ] Run green and verify exact direct plus descendant totals at the historical parity pin `17761cc1928fd916cf32a9c078d4a742bfcb32b8`. The verified seed has no same-actor overlaps, and the graph restricted to measured descendants matches the seed’s counted children. Assert both facts as fixture preconditions. Additional unmeasured children keep coverage partial. A changed graph or new overlap in a later snapshot is reported with scoped provenance. Maintain the distinction between elapsed, Actual, observed work wall time and trip qualification.

## Delivery evidence

[Reviewed pickup](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

Verified source `72ca2d2535248844b164014d7817bffec0e9fb7e` landed on trunk. GitHub Closed Completed and AITM-PY Done were verified.

[Source PR](https://github.com/kburson/aitm/pull/213) · [Signed CI](plan/hosted-verification-2.json) · [Source review](plan/post-ci-source-review.md) · [Implementing-agent sign-off](retro/2026-11-10-implementer-signoff.md)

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
    "agent_hours": 3.75,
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

