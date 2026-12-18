---
schema: "aitm.story/v0"
id: 1045
title: "Raise low per-file line and branch coverage above 90%"
created: "2026-12-06T14:59:45Z"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1045"
parent: null
children: []
blocked-by: []
priority: "P0"
estimate: {"hours": null}
---

# Raise low per-file line and branch coverage above 90%

Bring both applicable metrics strictly above 90% per file for the 161 files below 80% on either metric at the pinned Linux baseline. Use isolated unit tests for behavior and keep integration tests at external API boundaries. Verify the full automation suite remains within the 8% integration limit.

[Per-file coverage baseline](attachments/coverage-below-80.md) · [Machine-readable counts](attachments/coverage-below-80.csv)

[Integration inventory audit](attachments/integration-audit.md) · [Integration decisions by test](attachments/integration-dispositions.tsv)

[Delivery design](design/coverage-recovery.md) · [Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1051](https://github.com/kburson/aitm/pull/1051) · [Delivery retrospective and Agent Cost](retro/delivery.md) · [Per-file before-and-after evidence](attachments/coverage-before-after.csv) · [Final suite inventory](attachments/suite-landed-inventory.json)
