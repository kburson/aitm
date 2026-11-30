# Ten-second integration test warnings

[PR #621](https://github.com/kburson/aitm/pull/621) emits a GitHub Actions warning for each completed integration node whose setup, call and teardown exceed ten seconds. The five Core integration shards and both Usage integration categories retain JSON warning reports with exact pytest node IDs. Unit tests bypass this observer. Warning telemetry has no effect on suite success. The optional report-write failure emits its own warning.

| Identity | Value |
| --- | --- |
| Base and first parent | `71ccd18fb83fffaadaf3877d4d3937032df23887` |
| Head and second parent | `9f9839fded741759d566b8aebc840a916e6d8a05` |
| Synthetic merge | `f876bc695f0a6f5db589451bb9aaaa86e98bdf06` |
| Reviewed and delivered tree | `2a338144d9901dbabf0b0e59073427b2a9506470` |
| Verified trunk landing | `84069d66ceee6e25338eec987ec35e6ef03fba03` |

[Repository CI 46424639121](https://github.com/kburson/aitm/actions/runs/46424639121/attempts/1) and [Core CI 46424639169](https://github.com/kburson/aitm/actions/runs/46424639169/attempts/1) qualified the exact draft. Core 1,276 unit and 110 integration out of 1,386, Usage 1,644 unit and 142 integration out of 1,786. Both strict integration ratios and 92% floors passed. Repository coverage was 18,749/20,685 product and 1,082/1,161 helper lines. The exact hosted artifacts contained 13 distinct warnings across 110 Core integration nodes and three across 142 Usage integration nodes. These warnings are one run. The [three-run baseline inventory](2026-11-30-integration-timing-audit.md) covers all 22 nodes that crossed the line in at least one observed run on the earlier test tree.

The independent Grok 4.7 draft gate-control review returned PASS after reading the complete 112,253-byte packet with zero tool calls. Packet SHA-256 `fd160a900a8b3fdef4d4bd605c56bb471f74a8179dc0f5f1d4613ff2d0a6a14d`. Invocation and return observed `2026-11-30T13:09:01Z` and `13:10:22Z`. Provider engagement within that service interval remains unknown. The trusted exact-base verifier passed for the reviewed tree at `13:11:37.706295Z`. Readiness was observed at `13:11:40Z`. After the reviewed tree verifier passed again, GitHub recorded merge at `13:12:07Z`. GitHub and Git confirmed exact parents and tree at `13:12:10Z`.

[Exact trunk push CI 46426005938](https://github.com/kburson/aitm/actions/runs/46426005938/attempts/1) passed on the recorded landing. The coordinator verified the conclusion at `2026-11-30T13:15:54Z`.

| Agent and observed turn | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | ---: |
| Codex delivery | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 gate-control review | 0 | 40,740 | 5,016 | Unknown |

This is a separate CI prerequisite and does not advance an EP14 story or start an implementation clock.
