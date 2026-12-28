---
{
  "blocked-by": [
    357,
    358
  ],
  "blocking": [
    360
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-20-359-local-parity.json",
    "attachments/2026-11-20-359-trusted-verifier.json",
    "plan/2026-11-20-359-delivery-plan.md",
    "plan/2026-11-20-359-delivery.json",
    "plan/reviews/2026-11-20-359-grok-pr-review.md",
    "retro/2026-11-20-359-sign-off.md"
  ],
  "id": 359,
  "issue": "https://github.com/kburson/aitm/issues/359",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Run a local full sweep as category shards",
  "trips": []
}
---

# Run a local full sweep as category shards

[Issue](https://github.com/kburson/aitm/issues/359)

[GitHub issue #359](https://github.com/kburson/aitm/issues/359) · [Parent #356](../356/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 590. Priority P2. Size S.

Run a local full sweep as the category shards named by the accepted #357 and #358 receipts.

## Development

An agent can start one local full sweep and have the categories run in parallel. The ordinary affected-test command remains the short path. This story adds no CI job and no schedule.

Stay blocked until #357 and #358 are accepted.

## Acceptance criteria

- Provide one opt-in command for the local full sweep. Run eligible categories concurrently with the agreed private or exclusive resources, using the accepted mapping and platform rules.
- Reconcile the disjoint union of shard assignments and terminal test outcomes to the exact full collection. Refuse an overall pass when a required test, outcome, child witness or shard is missing, duplicated, failed, interrupted or ran against a different source.
- Prove parity against the serial reference, exercise one failing test and one missing worker result, and document the invocation and rerun behavior. Keep the ordinary affected-test command in its existing role.

[Delivery plan](plan/2026-11-20-359-delivery-plan.md).

[Local sweep candidate](https://github.com/kburson/aitm/pull/408).

[Verified delivery](plan/2026-11-20-359-delivery.json) · [Grok review](plan/reviews/2026-11-20-359-grok-pr-review.md) · [Sign-off](retro/2026-11-20-359-sign-off.md).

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

