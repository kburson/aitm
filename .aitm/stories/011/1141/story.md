---
schema: "aitm.story/v0"
id: 1141
title: "[Epic] Reliable delivery event capture and Actual measurement"
kind: "epic"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1141"
parent: 1
rank: 280
children: [1143, 1144, 1145, 1147, 1148, 1149, 1150, 1151, 1153, 1156]
blocking: []
blocked-by: []
created: "2026-12-10T13:13:43Z"
updated: "2026-12-12T19:09:31Z"
files: {"events":"events.jsonl","design":["design/actual-delivery-time-design.md"],"plan":["plan/actual-delivery-time.md","plan/2026-12-10-event-measurement-spikes.md","plan/2026-12-10-research-pickup.md","plan/2026-12-12-1141-verified-delivery-actual.md"]}
---

# [Epic] Reliable delivery event capture and Actual measurement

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
