---
{
  "blocked-by": [
    1200
  ],
  "blocking": [
    1203
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/enrollment.json",
    "plan/reviews/claude-e9e80e53b168.json",
    "plan/reviews/claude-e9e80e53b168.md",
    "plan/reviews/claude-f2c204e970fa.json",
    "plan/reviews/claude-f2c204e970fa.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1202,
  "issue": "https://github.com/kburson/aitm/issues/1202",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 03] Enroll delivery sessions at pickup and recover missed boundaries",
  "trips": []
}
---

# [Metrics 03] Enroll delivery sessions at pickup and recover missed boundaries

[Issue](https://github.com/kburson/aitm/issues/1202)

[GitHub issue #1202](https://github.com/kburson/aitm/issues/1202) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1218](https://github.com/kburson/aitm/pull/1218) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Capture the first accepted work request before research, delegation or implementation. Extend session-owned capture from #468 and the delivery recorder from #1141.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1200

## Acceptance criteria

- [x] Bind project, story, session, attempt, actor and clock origin before the first scoped action. Respect existing enrollment and privacy settings. An unavailable observer reports a capture gap.
- [x] Record requests for approval, responses, work continuing during a pause, terminal delivery notification and durable acknowledgments. Separate issue closure from final communication.
- [x] Restart after a lost acknowledgment and replay without duplicating or re-dating events. Detect missing starts, terminal flushes, clock reversal and a session switching stories.

## Verification and handoff

Provide a sanitized enrollment trace and recovery tests. Keep unrelated sessions and native logs outside published records.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.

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

