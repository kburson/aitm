---
{
  "blocked-by": [
    359,
    411
  ],
  "blocking": [
    361
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-20-360-acl-corrected-matrix.json",
    "attachments/2026-11-20-360-attempt-1-hold.json",
    "attachments/2026-11-20-360-first-hosted-refusal.json",
    "attachments/2026-11-20-360-hosted-acceptance.json",
    "attachments/2026-11-20-360-local-matrix.json",
    "attachments/2026-11-20-360-pr410-attempt-1-hold.json",
    "attachments/2026-11-20-360-pr410-retry-history.json",
    "attachments/2026-11-20-360-pr410-trusted-verifier.json",
    "attachments/2026-11-20-360-revised-local-matrix.json",
    "attachments/2026-11-20-360-serial-parity.json",
    "attachments/2026-11-20-360-trusted-verifier.json",
    "plan/2026-11-20-360-delivery-plan.md",
    "plan/reviews/2026-11-20-360-grok-pr-410-after-411.md",
    "plan/reviews/2026-11-20-360-grok-pr-410-review.md",
    "plan/reviews/2026-11-20-360-grok-pr-review.md",
    "retro/2026-11-20-360-sign-off.md"
  ],
  "id": 360,
  "issue": "https://github.com/kburson/aitm/issues/360",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Run a CI full sweep as category shards",
  "trips": []
}
---

# Run a CI full sweep as category shards

[Issue](https://github.com/kburson/aitm/issues/360)

[GitHub issue #360](https://github.com/kburson/aitm/issues/360) · [Parent #356](../356/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 600. Priority P2. Size S.

Run a CI full sweep as the same category shards delivered locally by #359.

## Development

A full CI sweep starts those suites as parallel jobs. The ordinary pull-request path map stays the short check. This story adds no schedule, no merge hold, and no failure flag.

Stay blocked until #359 is accepted. The schedule is #361.

## Acceptance criteria

- Expose a manual full-sweep CI workflow. Run the #359 category plan in parallel jobs when compatible, with an explicit runner for each required capability and custody of receipts per run and attempt.
- Verify exact source, expected shard set, collected IDs and test and child outcomes before emitting the overall verdict. Demonstrate hosted success and incomplete or failing run behavior. Include separate queue, setup and execution durations.
- Keep the ordinary hosted PR path-map and merge controls in their existing roles. #361 owns the scheduled trigger.

[Delivery plan](plan/2026-11-20-360-delivery-plan.md).

[Hosted sweep candidate](https://github.com/kburson/aitm/pull/409).

## Trusted image build

[#411](../../004/411/story.md) blocks this story. The trusted receipt must accept any observed build of the runner label the workflow requested. That label is not fixed at Ubuntu 24.04. A canonical run of PR #410 waits until this rule has landed. Do not fold the rule change into PR #410.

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

