---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/370-native-engagement-backfill-20261119-385.json",
    "plan/2026-11-19-385-shadow-matrix.md"
  ],
  "id": 385,
  "issue": "https://github.com/kburson/aitm/issues/385",
  "kind": "story",
  "origin": ".aitm/stories/003/370/plan/2026-11-19-370-hosted-integration-decision.md",
  "parent": 370,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Qualify the affected-test probe in hosted Ubuntu shadow runs",
  "trips": []
}
---

# Qualify the affected-test probe in hosted Ubuntu shadow runs

[Issue](https://github.com/kburson/aitm/issues/385)

[GitHub issue #385](https://github.com/kburson/aitm/issues/385) · [Parent #370](../370/story.md) · [Hosted decision](../370/plan/2026-11-19-370-hosted-integration-decision.md).

Qualify the Python affected-test probe from [#383](https://github.com/kburson/aitm/issues/383) in an advisory GitHub-hosted Ubuntu shadow run under [#370](https://github.com/kburson/aitm/issues/370). Use the existing probe and the repository's locked toolchain. Bind each result to the exact PR, base, head, tested commit and tree, runner identity, controls, and workflow attempt. Record the selected IDs and witnesses or the reason for a full or unavailable result.

## Acceptance

- Exercise representative same-repository PR changes on hosted Ubuntu, including an ordinary in-scope source edit with a provable narrow assignment, shared or dynamic dependencies, a rename or deletion, and a CI or configuration input. Include a controlled direct and transitive regression pair. List the cases and expected results before running them.
- Compare the graph assignment and its observed outcomes with a full run on the same tested tree and comparable runner environment. Record the current hosted path-map decision for each PR, the exact inventories and outcomes, and assignment size and elapsed time. Investigate every missed failure, missing outcome, or contradictory binding. Qualification requires zero missed failures across the matrix and at least one explained useful narrowing on real repository code.
- Exercise stale or mismatched PR identity, missing inventory, and incomplete full evidence. Preserve full or unavailable decisions when the evidence is uncertain. Keep shadow execution appropriately isolated with read-only permissions and separate advisory evidence.
- Publish the qualification result for a future promotion decision. The required workflow, path map, gate, verifier, branch protection, and pinned #355 command retain their current roles. The shadow result carries no merge authority.

[Portable probe qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/383/plan/2026-11-19-383-qualification.md)

## Hosted shadow result

The [qualification findings](../370/plan/2026-11-19-370-hosted-shadow-findings.md) record all seven hosted cases. The decision is to hold promotion. Real input assignments were full or unavailable, and fixture narrowing preserved the seeded failure outcomes. #385 closed as a completed experiment. The [suite-level qualification](../393/story.md) continues under #370.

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

