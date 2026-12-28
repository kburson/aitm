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
    "attachments/timing/checkpoint-13b4c207926dd374246c8f86-192.json",
    "attachments/timing/checkpoint-914933c0fe5384650622dbf3-192.json",
    "attachments/timing/checkpoint-b373219da36bade5170392a9-192.json",
    "attachments/timing/checkpoint-be43a7b55d7a027976b574d7-192.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-3.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/superseded-candidate-1.md",
    "plan/reviews/superseded-candidate-2.md",
    "retro/2026-11-10-implementer-signoff.md"
  ],
  "id": 192,
  "issue": "https://github.com/kburson/aitm/issues/192",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 B01] Render and filter the offline dashboard",
  "trips": []
}
---

# [#181 B01] Render and filter the offline dashboard

[Issue](https://github.com/kburson/aitm/issues/192)

[GitHub issue #192](https://github.com/kburson/aitm/issues/192) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L95)

Required predecessors #190. The proposed estimate is 3.75 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## B01. Render and filter the offline dashboard

- [ ] Test `test_offline_render_and_escaped_evidence` against an A05 snapshot with partial, missing and complete values and hostile story text. Assert valid scoped labels, direct/child detail, the planning commit and committer time, snapshot as-of, usage selector/cutoff/rate basis and per-measure timing evidence-through UTC and basis. Include an Unknown-watermark row. Reject a physically resolved output within a Git worktree, including a symlink into one. Story text cannot close the data script or inject markup, JS, or a link. A hostile destination in a link field is inert, and a valid story and evidence destination remains usable. The output contains all required assets and no automatic network request.
- [ ] Run red. Implement the standalone HTML renderer and command. Filter by epic, status and coverage. Show State, Last progress, Estimate with scope, Actual, elapsed or scoped age, Owner wait, Cost, and evidence coverage. Detail shows separate cutoffs, timing basis and phase/role contributions, direct plus descendant totals, and canonical links. Derive story links from the validated repository and numeric issue ID. For supplied evidence URLs, allow only parsed HTTPS URLs for the pinned GitHub repository and approved issue or commit-scoped planning blob paths. Reject other schemes, user information, ports, queries and noncanonical paths, and render their labels as text. Consume A05's totals without computing a second timing or pricing fold in the browser.
- [ ] Run green and open the fixture file offline. Verify the filters and one drilldown and its evidence watermark in a browser and retain the observation with the candidate. Preserve a local output path outside the tracked checkout.

## Delivery evidence

[Reviewed pickup](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

Verified source `fec3d8f685fd1d133bb9797d47c02552805e6bc1` landed on trunk. GitHub Closed Completed and AITM-PY Done were verified.

[Source PR](https://github.com/kburson/aitm/pull/221) · [Signed CI](plan/hosted-verification-3.json) · [Source review](plan/post-ci-source-review.md) · [Implementing-agent sign-off](retro/2026-11-10-implementer-signoff.md)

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

