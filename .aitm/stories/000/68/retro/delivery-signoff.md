# #68 delivery and sign-off

Signed by the implementing Codex agent at `2026-12-10T23:54:52Z`. [PR #1154](https://github.com/kburson/aitm/pull/1154) landed on `codex/491-integration` at `129e8c05a4d0e17ddd43b50e3658f85e8c141652`. The verified target tip has the approved head and base as ordered parents and exactly matches reviewed tree `5d8eed837a98ddbc79b8f8d8d80d1fa858cb8dd4`. Delivery passed with high confidence after independent source review, trusted verification, exact hosted CI and local performance qualification. [Verified landing](verified-landing.json) · [Signed CI evidence](../plan/pr-1154-reviewed-verifier.json)

The installed entrypoint passed the measured read limits on the full declared read routes. Each isolated local transition completed in 669–804 ms. Eight workers completed the full guarded suite in 7.75–9.16 s across five trials, with an 8.29 s median. Earlier candidates exposed the strict transition overrun. The reviewed runtime change batches native reads of pinned commit and tree facts and preserves the original validation after any unusable batch. The external-call guard caught the missing method policy entry, and the corrected revision passed both that guard and independent exact-tree policy review. The exploratory test copies were disposed of. [Exact results](../plan/pr-1154-hosted-exact-5f70622d.json)

#69 consumes this source and fixture for candidate-wheel qualification. The exact published-wheel gate and aggregate release work remain open under #491.

## Agent Cost

| Attributed turn | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Fixture, budgets and JIT review | 110,731 | 23,434 | 6,247 | $0.167251 | Unknown |
| Measurement isolation review | 21,301 | 8,516 | 6,673 | $0.102912 | Unknown |
| Transition batching replan review | 115,553 | 50,709 | 5,110 | $0.265475 | Unknown |
| Exact source and gate-control review | 367,093 | 66,181 | 9,124 | $0.392641 | Unknown |

Coverage is partial. The Codex turn spans multiple issues and only the retained review receipts have an exact #68 token split. Actual engagement is Unknown because the attributable agent-time intervals are unverified. Hosted and test wall time are retained in the qualification reports.
