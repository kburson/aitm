# #1401 · Signed delivery retrospective

Codex · Implementer and closure owner · Attempt 1 · 2026-12-23T01:16:53Z

[PR #1411](https://github.com/kburson/aitm/pull/1411) merged normally into trunk at 2026-12-23T01:16:23Z. I verified 897c216680e0b4ea188d5a82318467a25fc1bb42, parents ef367568f32a01fd5f0e5350e7ecea676a80d65a and 507be65cca2086cde122853bb45d94ec4f1d2d95, and the exact tested tree 6886378d7bbf6ad04ea0c0c8cb2ff13f80da2171. Native admission clear. Strict checks and trusted verifier passed before merge. [Plan and addendum](../plan/reviews/ordered.md) · [Independent SAR and XPR](../plan/reviews/source-1411.md) · [Installed results, CI and #1176 handoff](../plan/installed-1411.md).

I rebuilt both wheels offline at the landed commit. Both matched the candidate byte for byte. GitHub provider SHA-256 bad6929b3f028357dd8613ec05cf2e5182fb0680e48e7486866e5841661e05ab. Fresh private installation outside the checkout passed the four lost-response and moved-base scenarios and the Core marker ordering probe again. Private log SHA-256 c201fdb626cc3af7907a30ee85c92995f5a0574e3dc6313ec5914802a8cd8ea7. [Disposable reviewer qualification and removal](../plan/2026-12-22-1401-roles.md). No production grant or global installation change.

The installed provider previously had no authorized path to Core’s ordered operations. The new path keeps admission with Core and requires a separate broker for conditional writes and durable receipts. The historical Core compatibility pin cannot load the current registration API. Keep its existing checks separate from the installed current-Core path. #1176 must prove the real authenticated coordinator, broker and transport on authorized resources before activation. Review identity separation on one Mac is cooperative. No live merge claim.

Estimate 4 agent-hours. Partial Actual coverage. This delivery session was observed from 2026-12-23T00:30:37Z through 2026-12-23T01:16:53Z, including CI and review waits. Earlier trial time and engagement splits are incomplete. Numeric Actual, Codex token splits and billed total remain unknown.

## Agent Cost

Partial coverage for #1401 including controlled qualification and independent reviews. Provider-reported Grok API amounts are not verified bills. The receipt totals separately include cache reads and new inputs. Reasoning is included in output. Codex splits and billable totals are unknown.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex implementation and local checks | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 plan1 | 8832 | 23072 | 8239 | 0.03399796 | Unknown |
| Grok 4.7 plan2 | 8832 | 23282 | 8952 | 0.03559528 | Unknown |
| Grok 4.7 plan3 | 8832 | 23983 | 11011 | 0.04027232 | Unknown |
| Grok 4.7 plan4 | 8832 | 27828 | 9186 | 0.03916392 | Unknown |
| Grok 4.7 plan5 | 8832 | 28311 | 15645 | 0.05266872 | Unknown |
| Grok 4.7 source1 | 1664 | 32718 | 14294 | 0.05169088 | Unknown |
| Known subtotal | 45824 | 159194 | 67327 | 0.25338908 | Unknown |
