---
{
  "blocked-by": [],
  "blocking": [],
  "children": [
    1143,
    1144,
    1145,
    1147,
    1148,
    1149,
    1150,
    1151,
    1153,
    1156
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/actual-delivery-time-design.md",
    "plan/2026-12-10-event-measurement-spikes.md",
    "plan/2026-12-10-research-pickup.md",
    "plan/2026-12-10-spike-wave-review-packet.md",
    "plan/2026-12-12-1141-actual-delivery-checkpoint-pilot.json",
    "plan/2026-12-12-1141-actual-delivery-checkpoint.md",
    "plan/2026-12-12-1141-cutover-readiness.md",
    "plan/2026-12-12-1141-epic-endpoint-receipt.json",
    "plan/2026-12-12-1141-independent-native-epic-pilot.json",
    "plan/2026-12-12-1141-independent-native-epic-pilot.md",
    "plan/2026-12-12-1141-independent-pilot-endpoint-receipt.json",
    "plan/2026-12-12-1141-native-epic-first-run.json",
    "plan/2026-12-12-1141-native-epic-first-run.md",
    "plan/2026-12-12-1141-native-fault-witnesses.json",
    "plan/2026-12-12-1141-native-fault-witnesses.md",
    "plan/2026-12-12-1141-verified-delivery-actual.md",
    "plan/actual-delivery-time.md",
    "plan/reviews/2026-12-10-grok-4.7-findings-acceptance.json",
    "plan/reviews/2026-12-10-grok-4.7-findings-acceptance.md",
    "plan/reviews/2026-12-10-grok-4.7-research-sar.json",
    "plan/reviews/2026-12-10-grok-4.7-research-sar.md",
    "plan/reviews/2026-12-12-1141-exact-source-review-61295f8b.md",
    "plan/reviews/2026-12-12-1141-exact-source-review-e1dee418.md",
    "plan/reviews/2026-12-12-grok-4.7-actual-initial.json",
    "plan/reviews/2026-12-12-grok-4.7-actual-initial.md",
    "plan/reviews/2026-12-12-grok-4.7-actual-revised.json",
    "plan/reviews/2026-12-12-grok-4.7-actual-revised.md",
    "retro/2026-12-12-1141-delivery-actual-closeout.md"
  ],
  "id": 1141,
  "issue": "https://github.com/kburson/aitm/issues/1141",
  "kind": "epic",
  "origin": ".aitm/stories/011/1141/story.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Reliable delivery event capture and Actual measurement",
  "trips": []
}
---

# [Epic] Reliable delivery event capture and Actual measurement

[Issue](https://github.com/kburson/aitm/issues/1141)

Parent #1 · Rank 280

The owner approved the revised delivery design, including the Backlog and Ready for Planning exclusions. [Approved design](design/actual-delivery-time-design.md) · [Implementation plan](plan/actual-delivery-time.md).

The enhancement builds on #181 and #866. The M6 Viewer remains tracked under #247.

## Candidate and capture integrity

[Draft PR #1142](https://github.com/kburson/aitm/pull/1142) contains the delivery-time projection and capture validation. Native Core sequences and prefix digests detect damaged journal entries. Independent capture checkpoints detect incomplete producer evidence, including a missing terminal event. The production harness connection for pickup, user blockers and completion still needs qualification.

The read-only board dry run found 478 matched completed rows without qualified delivery timing. 393 of those rows have an existing numeric Actual. The cutover remains pending qualified capture and evidence recovery.

## Research-first plan

The owner converted this story to an epic and accepts incomplete historical records. The [research plan](plan/2026-12-10-event-measurement-spikes.md) tests event observability, recording durability, and ownership before production capture or calculation work. Five native child spikes cover the experiments. The prior candidate and measurements are retained as evidence.

[Accepted research pickup](plan/2026-12-10-research-pickup.md).

[Managed capture implementation plan](../1151/plan/2026-12-10-1151-managed-delivery-capture.md).

[Verified-event Actual implementation plan](plan/2026-12-12-1141-verified-delivery-actual.md).

[Independent Grok 4.7 calculation plan review · PASS](plan/reviews/2026-12-12-grok-4.7-actual-revised.md).

[Actual delivery implementation checkpoint](plan/2026-12-12-1141-actual-delivery-checkpoint.md) · [Draft PR #1162](https://github.com/kburson/aitm/pull/1162).

[Cutover readiness after #1156 close](plan/2026-12-12-1141-cutover-readiness.md).

[Four scoped native fault and recovery witnesses](plan/2026-12-12-1141-native-fault-witnesses.md).

[Verified delivery measurement closeout](retro/2026-12-12-1141-delivery-actual-closeout.md).

<details><summary>State history</summary>

```json
[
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

