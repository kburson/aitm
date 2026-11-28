# Delivery sign-off for #505

The Codex coordinator signs off on [selector leaf PR #604](https://github.com/kburson/aitm/pull/604). C95 binds the selected test obligations and fallback rule to the exact captured candidate and committed policy. It keeps invalid proof and failed execution out of the baseline fallback path. [Pickup and proof plan](../plan/2026-11-28-505-selection-and-integration.md) · [C35 delivery](../../../000/42/retro/2026-11-28-42-delivery.md) · [Exact installed selector proof](../plan/2026-11-28-pr-604-selector-proof.txt).

GitHub and Git verified integration landing `303727b4a87a32325d68784abf6fe916de6178ae`, ordered parents `38fb280f1ad7000a9c8baa38be836580bb93421f` and `3b17e07916b11684b0748df1edce71bfe237b084`, and reviewed tree `a3293c2ba680d6cea0e78b2a4242c44634d7f951`. The hosted synthetic merge was `3b63663295e93e147d5a3ab85539dfd3ccfc1b67`. [Exact landing receipt](../plan/2026-11-28-pr-604-delivery.json).

[Repository CI attempt 1](https://github.com/kburson/aitm/actions/runs/46187876276/attempts/1) · [Core CI attempt 1](https://github.com/kburson/aitm/actions/runs/46187876206/attempts/1) · [Trusted verifier before readiness](../plan/2026-11-28-pr-604-verifier-before-readiness.json) · [Independent post-readiness SAR](../plan/2026-11-28-pr-604-source-sar.md) · [Trusted verifier against reviewed tree](../plan/2026-11-28-pr-604-premerge-verifier.json) · [Seven branch gates](../plan/2026-11-28-pr-604-branch-gates.json).

| Full unique hosted Linux collection | Unit | Integration | Total | Strict ratio |
| --- | ---: | ---: | ---: | --- |
| aitm-core | 1,170 | 100 | 1,270 | 10,000 < 10,160 |
| aitm-usage | 1,644 | 142 | 1,786 | 14,200 < 14,288 |

One installed case exercises the exact selector in the C35 managed runner with real Git, uv, a locked wheel and subprocesses. Its captured-export and contained Linux runs prove selection, baseline fallback, hold, exact stale proof refusal, and actual failed execution without another launch. Twenty-four deterministic tests qualify input binding, registration, proof validation and the policy outcomes. #505 remains open for exact aggregate admission. These are manual delivery records. Runtime transition and implementation clock are both false.

## Agent Cost

| Agent and observed turn | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | --- |
| Codex coordination and implementation | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 qualifying source SAR | 3,200 | 30,757 | 13,066 | Unknown |
