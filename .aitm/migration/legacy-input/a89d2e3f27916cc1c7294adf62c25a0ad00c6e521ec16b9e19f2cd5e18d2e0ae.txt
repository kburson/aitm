---
schema: "aitm.story/v0"
id: 695
title: "[External adapters C05] Reconcile integration topology and retire the legacy bypass baseline"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/695"
parent: 642
children: [841, 842, 847, 849, 855, 861, 865, 870, 871, 880, 884, 888, 890, 892, 894, 896, 898, 900, 902, 904, 906, 908, 910, 912, 914, 916, 918, 919, 921, 924, 926, 928, 930, 931, 934, 936, 937, 938, 940, 941, 943, 945, 947, 948, 950, 951, 953, 954, 955, 957, 958, 960, 961, 962, 964, 965, 966, 968, 969, 970, 971, 973, 974, 975, 976, 978, 979, 980, 982, 983, 985, 986, 987, 989, 990, 991, 992, 994, 995, 996]
blocking: [696]
blocked-by: [647, 659, 660, 662, 663, 664, 665, 666, 672, 674, 677, 678, 680, 681, 682, 683, 684, 685, 686, 687, 688, 689, 690, 691, 692, 693, 694, 757, 762, 763, 764, 769, 770, 772, 777, 778, 779, 780, 783, 784, 795, 796, 797, 798, 799, 800, 801, 811, 812, 813, 817, 818, 819, 828, 829, 830, 831, 832, 839, 841, 842, 847, 849, 855, 861, 865, 870, 871, 880, 884, 888, 890, 892, 894, 896, 898, 900, 902, 904, 906, 908, 910, 912, 914, 916, 918, 919, 921, 924, 926, 928, 930, 931, 934, 936, 937, 938, 940, 941, 943, 945, 947, 948, 950, 951, 953, 954, 955, 957, 958, 960, 961, 962, 964, 965, 966, 968, 969, 970, 971, 973, 974, 975, 976, 978, 979, 980, 982, 983, 985, 986, 987, 989, 990, 991, 992, 994, 995, 996]
created: "2026-12-02T14:37:15Z"
updated: "2026-12-03T07:19:38Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Reconcile integration topology and retire the legacy bypass baseline

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/695)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03, F02, F03, F04, F06, F07, F08, F09, H06, H08, H11, H12, R02, R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, D01, D02, D03, C04

## Scope

Reconcile every baseline entry, remove the empty temporary allowlist for legacy bypasses, and update collection/timing metadata with evidence. Keep declared qualification limitations linked to C06.

Primary locations: tools/ci/category_sweep_catalog.tsv, tools/ci/core_integration_durations.json, .github/workflows.

## Acceptance

- [x] Run matched coverage and outcomes, enforce unchanged floors and ratio, and confirm no node or bypass remains without verified ownership. Split unexpected remaining implementation into separate <=4h stories before closure.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [x] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Final integration reconciliation](plan/final-acceptance.md) records the landed guard, matched suite outcomes, timing provenance and Linux process receipts. [Guard and integration audit progress](plan/audit-progress.md) retains the ownership history.

[Core Git residual source triage](plan/core-git-residual-triage.md) records confirmed workflow callers and existing adapter ownership.

[Usage filesystem and SQLite residual triage](plan/usage-residual-triage.md) records observed ownership, candidate native witnesses, and the remaining scoped calls.

[CI incident test dispositions](plan/ci-incident-test-disposition.md) cover all 15 currently integrated nodes and their required native or fake successor.

[Exact Linux Core duration sample](plan/core-linux-duration-sample.json) joins every stable integration node to the matching hosted duration and host outcome. This supplies a provisional input for the final matched refresh. [Hosted Core run](https://github.com/kburson/aitm/actions/runs/47126634812).

[Tooling source triage](plan/tooling-residual-triage.md) locates direct CI and qualification calls. [CI runtime test dispositions](plan/tooling-test-dispositions.md) identify native process and filesystem contracts and fake-backed workflow assertions.

[Deferred platform validation and receipt policy](../694/plan/deferred-platform-validation.md).

[Exact residual ownership review](plan/exact-residual-ownership-9fc8e73f.md) records Core, Usage and tooling inventories and delivery slices.
