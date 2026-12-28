---
schema: "aitm.story/v0"
id: 694
title: "[External adapters C04] Qualify the Git version matrix and suite process budgets"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/694"
parent: 642
children: [863, 868, 874, 875, 876, 877, 878, 885]
blocking: [695]
blocked-by: [649, 650, 651, 652, 653, 654, 655, 656, 657, 680, 752, 755, 781, 782, 786, 802, 820, 825, 826, 827, 833, 834, 836, 837, 863, 868, 877, 878, 885]
created: "2026-12-02T14:37:14Z"
updated: "2026-12-03T07:17:22Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify the Git version matrix and suite process budgets

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/694)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · G02, G03, G04, G05, G06, G07, G08, G09, G11, R02

## Scope

Pin/report actual binaries, versions and supported object formats for each adapter. Reuse the baseline macOS and Linux binaries or record exact verified replacements. Keep network Git evidence separate by transport.

Primary locations: .github/workflows/core-ci.yml, tools/ci, docs/platform-requirements.md.

## Acceptance

- [x] Observe fixture phases and descendants. Require zero workflow starts, <10 per named witness within a host and version lane, and <=100 across all required qualification lanes combined. Fail closed when the observer cannot account for a material call path. Verify exact candidates and landed trunk.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [x] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Git witness and process-budget audit](plan/witness-roster.md). The grouped file-transport witnesses and aggregate exceed the accepted limits. Full platform accounting and remediation remain open.

[Later transport and macOS observer probes](plan/file-transport-follow-up.md). Linux helper accounting and Windows NTFS accounting are delivered. Grouped limits and complete macOS accounting remain open.

[G11 landed budget evidence](plan/g11-budget-delivery.md). The calibrated Linux named witness passed at nine starts. Aggregate and complete Darwin accounting remain open.

[Calibrated local Linux witness roster](plan/linux-roster-progress.md) records 74 observed starts across ten named receipts, the relative-hook observer refusal, and the macOS requirement.

[Calibrated hosted R02](plan/r02-hosted-observation.md) measured five Git starts. [Matched-source lane evidence](plan/latest-witness-matrix.md) recorded at least 123 combined starts against the limit of 100.

[Exact landed Linux workflow observation](plan/workflow-zero-proof.md) measured zero Git starts across 4,880 workflow tests.

[Current trunk Linux and Windows refresh](plan/current-trunk-platform-refresh.md).

[G02 fixture budget follow-up #863](https://github.com/kburson/aitm/issues/863).

[Hosted Apple process observer follow-up #868](https://github.com/kburson/aitm/issues/868).

[Exact matched hosted Darwin matrix](plan/hosted-darwin-matched-matrix.md) accounts for 161 starts across the three hosts.

[Platform-specific test and CI placement audit](plan/platform-ci-inventory.md).

[Deferred platform validation and receipt policy](plan/deferred-platform-validation.md).

[Isolated native platform sweep #878](https://github.com/kburson/aitm/issues/878) precedes the reactive observer cutover.

[Exact 2d2b038d Linux Git process receipts](plan/trunk-2d2b038d-linux-receipts.md) record 66 named-witness starts and zero across 4,899 workflow tests.

[Minimum Git qualification roster for review](plan/minimum-git-qualification-roster-proposal.md) preserves the 100-start cap and calls for fresh matched evidence after scope review.

[Approved Linux-first roster](plan/minimum-git-qualification-roster-proposal.md) is the closure scope. [Exact qualification mode #885](https://github.com/kburson/aitm/issues/885) carries the remaining matched proof.

[Approved roster Linux receipts](plan/approved-roster-linux-4ecdc3de.md) record 66 witness starts and zero across 4,901 workflow tests at the intended native qualification source.

[Exact native qualification request](../../008/885/retro/native-qualification-request.md) links the single authenticated macOS and Windows batch and matching Linux receipts.

[Delivery, authenticated qualification and Agent Cost](retro/delivery.md).
