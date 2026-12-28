---
{
  "blocked-by": [
    190
  ],
  "blocking": [
    193
  ],
  "children": [],
  "estimate": {
    "agent_hours": 2.75,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/checkpoint-34d8ea735e82e03bd3850bc0-191.json",
    "attachments/timing/checkpoint-7c9a3239e0459ed8fb3dca3c-191.json",
    "attachments/timing/checkpoint-df26a539a717771bb22c9d59-191.json",
    "attachments/timing/live-pilot-a06-191.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-2.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/superseded-candidate-1.md",
    "retro/2026-11-10-implementer-signoff.md"
  ],
  "id": 191,
  "issue": "https://github.com/kburson/aitm/issues/191",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A06] Prove one live manual capture and board readback",
  "trips": []
}
---

# [#181 A06] Prove one live manual capture and board readback

[Issue](https://github.com/kburson/aitm/issues/191)

[GitHub issue #191](https://github.com/kburson/aitm/issues/191) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L88)

Required predecessors #190. The proposed estimate is 2.75 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A06. Prove one live manual capture and board readback

- [ ] Select an approved child and recorder at pickup. Retain one evidenced turn, in-turn tool wait, scoped switch and explicit owner request/response. If an endpoint cannot be verified, record the gap. Verify the declared observation against its safe source reference.
- [ ] Publish one sanitized receipt and its exact registration in the child's planning record in the same commit. Rebuild from another checkout with that commit pinned and confirm the observed change. Retry the same batch with identical bytes and registration. It is a no-op once readback proves the first commit. Verify there is one contribution.
- [ ] As the named operator, reconcile the target GitHub item and existing value before projecting Actual and coverage together from the reviewed snapshot. Set and read back an interim Pending verification coverage label before writing the numeric Actual. Read the numeric result back, then set the final coverage label and verify both fields against the snapshot. If any write is interrupted or its result is uncertain, read both fields and reconcile against the exact intended snapshot before retrying. Test interruption after the interim label and after the numeric write. Hold a stale or conflicting item for reconciliation. Set Cost only with complete coverage from A04’s verified report binding for the exact target scope and selector. Retain the verified export/report identity, coverage and readback. Keep an unsupported Cost field blank where no valid value exists.
- [ ] Record the reproducible capture and readback instructions in `operator.md`. The evidence links the leaf, planning commit, timing watermarks and board readback without private payloads.

## Delivery evidence

[Reviewed pickup](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

Verified source `aa7dff45156919bcbe34d0489335949259bc584a` landed on trunk. GitHub Closed Completed and AITM-PY Done were verified.

[Source PR](https://github.com/kburson/aitm/pull/220) · [Signed CI](plan/hosted-verification-2.json) · [Source review](plan/post-ci-source-review.md) · [Implementing-agent sign-off](retro/2026-11-10-implementer-signoff.md)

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
    "agent_hours": 2.75,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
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

