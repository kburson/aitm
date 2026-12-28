---
{
  "blocked-by": [],
  "blocking": [
    423
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-24-422-trusted-pr-424.json",
    "retro/2026-11-24-422-sign-off.md"
  ],
  "id": 422,
  "issue": "https://github.com/kburson/aitm/issues/422",
  "kind": "spike",
  "origin": ".aitm/stories/004/422/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Measure test automation timing, coverage, and sharding",
  "trips": []
}
---

# [Spike] Measure test automation timing, coverage, and sharding

[Issue](https://github.com/kburson/aitm/issues/422)

[GitHub issue #422](https://github.com/kburson/aitm/issues/422)

## Question

Where does test automation spend its time, what parallelism does it actually achieve, and how much wall time does sharding save with code coverage collected?

## Evidence to deliver

- Inventory automated test lanes and their operating systems, triggers, coverage configuration, and evidence sources. Include ordinary PR CI, helper tests, affected/mapped checks, and the scheduled category sweep. Flag coverage-disabled lanes and any gaps in artifact retention.
- Produce a machine-readable per-test table keyed by run attempt, lane, shard, worker, node ID, and attempt. Include setup, call, teardown, elapsed test time, and outcome. Report skips, collection errors, retries, and child processes where observable.
- Measure job and test-worker concurrency separately using observed time intervals. Report configured and observed workers, peak concurrency, overlap, aggregate worker time, and longest shard. Separate queue, bootstrap, collection, test execution, coverage processing, and artifact upload.
- Compare serial and sharded runs at the same source tree, runner class, test inventory, and coverage settings. Verify test union, outcomes, and coverage parity. Report wall-clock speedup, imbalance, and added overhead. Label existing sweep evidence separately when it uses different coverage settings.
- Preserve raw receipts and a concise results report with source SHA, run IDs and attempts, commands, coverage totals, and limitations. Hand the baseline to the TIA spike.

Use an isolated worktree and a disposable draft PR for experiments. Leave the draft unmerged.

Experiment workspace: [draft PR #424](https://github.com/kburson/aitm/pull/424).

## Delivery

The owner approved delivery and closure after the experiment. [PR #424](https://github.com/kburson/aitm/pull/424)
merged to `trunk` at `45db935ac73911b95320a3e38d19f177cedd4fd2`. GitHub closed this spike and
Project 24 shows Done. [Delivery sign-off](retro/2026-11-24-422-sign-off.md)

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

