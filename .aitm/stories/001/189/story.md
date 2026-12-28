---
{
  "blocked-by": [
    186
  ],
  "blocking": [
    190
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
    "attachments/timing/checkpoint-119b4853ab4bbdb79762038a-189.json",
    "attachments/timing/checkpoint-575c7953b82ab2ae85431c8e-189.json",
    "attachments/timing/checkpoint-9950117f8f54d1a30a78260b-189.json",
    "attachments/timing/checkpoint-fd3e887a135dc0bdde72e3b5-189.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-1.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/jit-review-v1.md",
    "plan/reviews/jit-v1.md",
    "retro/2026-11-10-implementer-signoff.md"
  ],
  "id": 189,
  "issue": "https://github.com/kburson/aitm/issues/189",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A04] Resolve a pinned usage report",
  "trips": []
}
---

# [#181 A04] Resolve a pinned usage report

[Issue](https://github.com/kburson/aitm/issues/189)

[GitHub issue #189](https://github.com/kburson/aitm/issues/189) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L76)

Required predecessors #186. The proposed estimate is 3 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A04. Resolve a pinned usage report

- [ ] Test `test_select_one_registered_usage_report` with two reports for one story at different cutoff and rate identities, one missing story, one partial price and one conflicting candidate. Exercise an operator-verified monitor export identity, then a self-asserted assurance claim, mismatched export digest, mismatched selector and wrong story scope. Only the verified evidence contributes. Assert only the selected report is visible, that an evidenced supersession within it is deterministic, and that an absent or conflicted row is Unknown. Replayed identities and overlapping descendant rows cannot inflate cost.
- [ ] Run red. Implement `select_usage` over A01's registrations. Select the project, original report/sequence, UTC window and cutoff, rate card and pricing basis together. Require one effective direct receipt per story. Bind Cost admission to A01’s embedded verification record and evidence registration. Match its report identity and source digest to the verified fixed source binding, subject and selector to the direct usage receipt, and rate basis, coverage and sanitized data digest to the selected evidence. Check that binding, including the sanitized data digest in the committed evidence. Reject a receipt self-assertion or mismatch as Unknown. Preserve resolved digests and exact decimal subtotals. Compute inclusive totals using the A01 parent graph, which is the same graph used for timing. Mark incomplete price or attribution independently. A manually asserted timing record carries no token amount or rate.
- [ ] Run green with a sanitized fixture. Verify stable selection and separate cost coverage when timing evidence changes. Keep monitor report/export and C44 import authority with #100 and #2.

## Delivery evidence

[Reviewed pickup](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

Verified source `f7646bc4da35173e9b0e468e4810b4e9265b0f47` landed on trunk. GitHub Closed Completed and AITM-PY Done were verified.

[Source PR](https://github.com/kburson/aitm/pull/212) · [Signed CI](plan/hosted-verification-1.json) · [Source review](plan/post-ci-source-review.md) · [Implementing-agent sign-off](retro/2026-11-10-implementer-signoff.md)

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

