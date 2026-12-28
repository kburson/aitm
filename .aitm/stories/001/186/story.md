---
{
  "blocked-by": [],
  "blocking": [
    187,
    189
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
    "attachments/timing/native-f708a11bffdede26cf3e6abe-186.json",
    "plan/delivery-checklist.md",
    "plan/hosted-verification-hold-r3.json",
    "plan/hosted-verification-r4.json",
    "plan/hosted-verification.json",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/reviews/jit-review-v1.md",
    "plan/reviews/jit-v1.md",
    "plan/source-review-r4.md",
    "retro/2026-11-10-planning-evidence-intake.md"
  ],
  "id": 186,
  "issue": "https://github.com/kburson/aitm/issues/186",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 A01] Admit and register planning evidence",
  "trips": []
}
---

# [#181 A01] Admit and register planning evidence

[Issue](https://github.com/kburson/aitm/issues/186)

[GitHub issue #186](https://github.com/kburson/aitm/issues/186) · [Parent #181](../181/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/fd5b22ff0c33c582dd9a0926435d071f09ac6156/.aitm/stories/001/181/plan/story-timing-dashboard-implementation-plan.md#L57)

Required predecessors None. The proposed estimate is 3.75 implementation agent-hours. Recheck scope and estimate at the leaf’s own refinement and JIT.

## Accepted plan excerpt

## A01. Admit and register planning evidence

- [ ] Test `test_pinned_tree_and_receipt_registration`. Build a small Git fixture containing a valid receipt and matching evidence event, an unregistered file, a path escape, mismatched digest, future-dated event and duplicate JSON key. Include identical duplicate registration (one receipt), one path with conflicting digests or a rewritten payload at the same path (held), and a subject/scope mismatch (held). Test declared and missing estimate scope. Move the branch and edit the worktree after pinning. Assert the original tree still supplies only its registered valid bytes, with an attributable gap for invalid inputs. Reject an as-of earlier than the commit and exclude later-recorded facts with coverage reasons.
- [ ] Run the A01 focused tests red. Implement the reader using Git objects and typed inputs. Test the one legacy exception. Admit only #181’s existing `historical-actual-backfill` event by matching `data.receipt_sha256` to the exact JSON path in its `data.evidence` list and to design SHA-256 `8d619b606cfd0142c46da7402ee52c20b95d3a78725894c12cc385309342b139`. Ignore its companion Markdown entries for timing. Reject any wrong story, path, digest or second registration that purports to introduce another seed. Expose the admitted seed bytes for A02, with missing typed dimensions kept Unknown. For v1, use explicit `core.evidence.recorded` kinds `story-timing-receipt` and `story-usage-receipt`, a relative path, SHA-256 and subject scope. Accept only bounded regular file blobs at registered paths under the subject's `attachments/timing/`. Bind path and scope to the subject. Resolve ancestry from the story records and relationship facts in the pinned tree. Ignore dependency edges and retain malformed or cyclic ancestry as a scoped gap. Use that graph in both projectors. Reject ambiguous or malformed records without accepting new workflow authority.
- [ ] Write the operator checklist with a fixed batch-plus-story path, stable observation ID, evidenced scope/phase/attempt, actor/role, start/end and recording UTC, safe evidence reference and coverage. Show one receipt and event pair. Use `python -m tools.story_dashboard.evidence --repo PATH --commit SHA --as-of UTC --receipt FILE --registration FILE` before publication, with both optional files supplied together. Without them the command validates the registered tree. Publish receipt and registration together. Confirm exact bytes after an uncertain write.
- [ ] Run green and retain the test output and exact candidate. An operator can prepare and validate sanitized receipts after this leaf.

## Delivery evidence

[Accepted design, plan and JIT](plan/jit.md) · [Independent pickup review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md)

## Delivered

[Source PR #196](https://github.com/kburson/aitm/pull/196) · [Capture guide](https://github.com/kburson/aitm/blob/679c328204ab797aabdc9a9f93fbf1085d03bb65/tools/story_dashboard/capture.md) · [Signed CI](plan/hosted-verification.json) · [Independent source acceptance](plan/post-ci-source-review.md) · [Implementer sign-off](retro/2026-11-10-planning-evidence-intake.md).

The approved source landed on trunk at `679c328204ab797aabdc9a9f93fbf1085d03bb65`. GitHub issue closure and Project Done were verified. #187 and #189 can proceed through their own gates.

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

