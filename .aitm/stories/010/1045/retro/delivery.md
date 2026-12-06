# #1045 delivery

Trunk `8dfaae66b90775b3166184cdbbfc5a12c199f01d` passed the final Linux coverage publication. All 162 affected files exceed 90% on every applicable line and branch metric. The original 161-file inventory was augmented by `tools/ci/tia/probe.py` after qualification. All affected denominators match the pinned baseline. One Core file has no eligible branches. [Exact publication](https://github.com/kburson/aitm/actions/runs/47675928663/attempts/1) · [Per-file counts and missing arcs](../attachments/coverage-before-after.csv) · [Publication receipt](../attachments/coverage-publication.json)

| Component | Affected files | Lowest line coverage | Lowest applicable branch coverage |
| --- | ---: | ---: | ---: |
| Core | 87 | 91.11% (41/45) | 90.28% (65/72) |
| Usage | 35 | 94.41% (135/143) | 91.78% (134/146) |
| Tooling | 40 | 91.36% (275/301) | 90.38% (47/52) |

The TIA selection change moved 38 cases to injected snapshots and retained the Git and snapshot boundary witnesses. That first slice brought integration to 430 of 5,602 cases (7.68%). Adding isolated coverage cases brought the full suite to 430 of 7,843 (5.48%). The audit reconciled Core, tooling and Usage collections on Linux and Darwin against the pinned cross-platform case inventory. [TIA PR #1046](https://github.com/kburson/aitm/pull/1046) · [TIA audit](../attachments/tia-isolation-inventory.json) · [Landed inventory](../attachments/suite-landed-inventory.json)

The first expanded publication exposed missing runner prerequisites. The correction added the exact Git history required by the existing TIA witnesses and the checksum-pinned GitHub CLI required by the offline attestation witness. The published Python report excludes the authorized macOS Grok pilot directory and the inline browser JavaScript. [Measurement scope](../attachments/measurement-scope.md)

The Core coverage PR is the story's linked delivery. The preceding slices delivered TIA isolation, report scope and runner corrections, tooling coverage, and Usage coverage. [Linked PR #1051](https://github.com/kburson/aitm/pull/1051) · [#1046](https://github.com/kburson/aitm/pull/1046) · [#1047](https://github.com/kburson/aitm/pull/1047) · [#1048](https://github.com/kburson/aitm/pull/1048) · [#1049](https://github.com/kburson/aitm/pull/1049) · [#1050](https://github.com/kburson/aitm/pull/1050)

The registered review CLI was unavailable. Independent reviewers authenticated the exact candidates and hosted runs. The repository verifier passed for each merge tree, including final Core tree `8881396cd4c0027a340ac7e7ccaf9f4d176e3e37`. [Delivery checklist](../plan/delivery-checklist.md) · [Final trusted verifier receipt](../attachments/core-trusted-ci.json)

## Agent Cost

| Agent activity | Cached input tokens | New input tokens | Output tokens | Verified billed USD |
| --- | ---: | ---: | ---: | --- |
| Codex coordination and delivery | 86,732,800 | 450,415 | 146,432 | Unknown |
| Parallel implementation and independent reviews | Unknown | Unknown | Unknown | Unknown |
| **Known subtotal** | 86,732,800 | 450,415 | 146,432 | Unknown |

The known subtotal is the change in native usage between the last observation before #1045 delivery and the closeout observation at `2026-12-06T16:57:52.794Z`. New input subtracts cache reads from gross input. The receipt retains observation timestamps and event hashes. Later activity and independent agent usage are outside the observed subtotal. [Agent Cost receipt](../attachments/agent-cost.json)
