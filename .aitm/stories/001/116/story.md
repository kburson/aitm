---
{
  "blocked-by": [
    114
  ],
  "blocking": [
    117
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/capture-liveness-pickup-r1-review.md",
    "plan/capture-liveness-pickup-r1.md",
    "plan/capture-liveness-pickup-r2-review.md",
    "plan/capture-liveness-pickup-r2.md",
    "plan/capture-liveness-pickup-r3-review.md",
    "plan/capture-liveness-pickup.md",
    "plan/delivery-checklist.md",
    "plan/jit-review.md",
    "plan/jit-round-1.md",
    "plan/jit-round-2.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "plan/source-review-attempt-1.md",
    "plan/source-review-attempt-2.md",
    "plan/source-review-attempt-3.md",
    "retro/2026-11-10-legacy-and-scanner.md",
    "retro/2026-11-10-monitor-inbox.md",
    "retro/2026-11-10-monitor-registry.md"
  ],
  "id": 116,
  "issue": "https://github.com/kburson/aitm/issues/116",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M06] Registry and capture epochs",
  "trips": []
}
---

# [M06] Registry and capture epochs

[Issue](https://github.com/kburson/aitm/issues/116)

[GitHub issue #116](https://github.com/kburson/aitm/issues/116) · [Parent #100](../100/story.md) · [Accepted plan leaf M06](../100/plan/multi-project-usage-monitor-implementation-plan.md#m06-explicit-registrations-and-capture-epochs)

**Required predecessors** [M04 #114](../114/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M06. Explicit registrations and capture epochs

**Files** Create `S/monitor_registry.py`, `S/monitor_control.py` and `T/test_monitor_registry.py`. Extend `S/cli.py` with `monitor project register --config FILE`, `monitor source approve --config FILE`, `monitor project anchor add --project UUID --config FILE`, `monitor capture enable|disable --project UUID --source ID` and `monitor command status --id ID`.

**Contract** `Registry.register_project(request: ProjectRegistrationRequest) -> RegisteredProject` and `Registry.set_permission(change: CaptureChange, boundary: VerifiedBoundary) -> CaptureEpoch`. Store owner-approved roots and project-to-provider permission edges outside Git. Resolve physical anchors and reject cross-project identical or nested anchors. A project’s immutable identity survives display-name and remote changes. Store an optional default driver per project and enforce the adopted legacy registry refusals. Preserve per-stream enrollment, disable and re-enable boundaries. `ControlInbox.enqueue(command: ControlCommand) -> ControlReceipt` stores owner-authorized commands with stable request IDs in a private inbox. Only the monitor writer applies them after validation. Bootstrap registration before activation uses the same command contract under the coordinator lease, and an enqueue receipt does not claim the boundary was applied.

- [ ] Write `test_two_clones_share_identity_but_nested_foreign_anchor_fails`, `test_disable_reenable_excludes_late_disabled_interval` and `test_revoked_root_is_not_reread_for_prior_revision`. Assert pre-disable admitted work can settle where authorized, a crossing unsplittable span is a gap, and re-enable cannot backfill the disabled interval.
- [ ] Run red. Implement registration and epoch matching, then run green with `test_scan.py`. Test exact command retries and the distinction between queued and applied status. Commit M06.

[Accepted independent pickup](plan/jit.md) · [Review iterations](plan/jit-review.md).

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

