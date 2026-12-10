---
schema: "aitm.story/v0"
id: 1141
title: "Measure Actual as delivery time for stories and epics"
kind: "story"
state: "plan"
issue: "https://github.com/kburson/aitm/issues/1141"
parent: 1
children: []
created: "2026-12-10T13:13:43Z"
updated: "2026-12-10T13:22:19Z"
files: {"events":"events.jsonl","design":["design/actual-delivery-time-design.md"],"plan":["plan/actual-delivery-time.md"]}
---

# Measure Actual as delivery time for stories and epics

The owner approved the revised delivery design, including the Backlog and Ready for Planning exclusions. [Approved design](design/actual-delivery-time-design.md) · [Implementation plan](plan/actual-delivery-time.md).

The enhancement builds on #181 and #866. The M6 Viewer remains tracked under #247.

## Candidate and capture integrity

[Draft PR #1142](https://github.com/kburson/aitm/pull/1142) contains the delivery-time projection and capture validation. Native Core sequences and prefix digests detect damaged journal entries. Independent capture checkpoints detect incomplete producer evidence, including a missing terminal event. The production harness connection for pickup, user blockers and completion still needs qualification.

The read-only board dry run found 478 matched completed rows without qualified delivery timing. 393 of those rows have an existing numeric Actual. The cutover remains pending qualified capture and evidence recovery.
