# #1399 · Product retrospective and sign-off

## Delivery verification · 2026-12-22T15:37:35Z

[PR #1407](https://github.com/kburson/aitm/pull/1407) merged normally on trunk at 2026-12-22T15:27:09Z. Verified remote 58655ed3bdb9499cfa3958d0132235abc8853944 with literal parents 5a2b0f7897272eae3c89d2b16337d6c9d44b798f and e3b9920c3ac377c3201d957e21182a9a51fd5253 and identical reviewed tree d4c86798e58db333ba7328cbd3be50e07b51ee9c. [SAR and XPR](../plan/reviews/source-1407.md) accepted. Admission clear. Rechecked strict checks, required reviews, merge status and trusted verifier before merge. Core-only scope outside native Usage and Effort sweeps.

Built isolated Core 0.1.0 from clean landed trunk with identical wheel SHA-256 6f8e69f2b80e0991c2250818f1691fe6af7304c11bbdb8affa87f634b85a17e4. On a file-only copy of planning af14cab4cf64fd83c93d6e18b430311e4dcc0d79, prior fixture approval 86ff77ea4 then declaration 9ab88d819, two identical predictions, stale refusal without ref movement, apply 04ce17c18265cdf6d1ec89e000a8b2ac2433a380 and matching cold replay. Payload 4e86be5571415c79d1a60cdc6b6fa2803f6750ba6bf0e4117881640b889712f9. Original tree restored from backup with identical audit. Verified 803 identities including 801 lifecycle streams and immutable #594 and #595. Preserved 744 parent relationships including #614 and #1141 under #1, 104 historical pairs and 1,437 dependencies. Zero cutover blockers. All 52 issuance holds remained unchanged. Each story #470 through #521 has unresolved-plan-entry-source at line 1 of its own events.jsonl on that planning revision. Keep issuance blocked there. Private execution log digest 499a8b30855f8d92f21645c1a9524c5efa062b28d7052f70603009f4d2bf0a5d.


Signed by Codex, implementing and closure agent, attempt 1, 2026-12-22T15:37:35Z. Delivered with high confidence for the reviewed migration scope. The accepted design and plan match landed behavior. The initial snapshot fix exposed a second assumption about missing lifecycle events. Preserving historical records required reserving IDs and protecting both ends of relationships. The isolated experiment prevented shipping a dataset constant. The initial source review exhausted its turn without a verdict. A smaller complete packet restored independent review. Future rehearsals should inventory lifecycle gaps and both Git histories before estimating.

Estimate 4 agent-hours. Issue created 2026-12-22T13:35:43Z. Wall interval includes overlapping investigations, CI and review waits. Actual engagement, idle and billable totals unknown. Partial coverage only. No live declaration, release, global replacement or activation. #1402 owns real adoption.

## Agent Cost

Partial coverage for #1399 including the isolated experiment and independent reviews. Provider-reported Grok API amounts are not verified bills. The receipt totals separately include cache reads and new inputs. Reasoning is included in output. Codex splits and billable totals are unknown.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex implementation and local checks | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 plan1 | 9728 | 12504 | 7782 | 0.02603176 | Unknown |
| Grok 4.7 plan2 | 9728 | 12520 | 4800 | 0.01995936 | Unknown |
| Grok 4.7 plan3 | 9728 | 11437 | 1078 | 0.01163004 | Unknown |
| Grok 4.7 plan4 | 1664 | 19905 | 3297 | 0.02054416 | Unknown |
| Grok 4.7 plan5 | 9728 | 12359 | 6822 | 0.02397476 | Unknown |
| Grok 4.7 results1 | 1536 | 28483 | 10527 | 0.04110464 | Unknown |
| Grok 4.7 results2 | 9728 | 23269 | 8529 | 0.03487584 | Unknown |
| Grok 4.7 results3 | 9344 | 24831 | 15576 | 0.0502486 | Unknown |
| Grok 4.7 plan6 | 9728 | 14975 | 5707 | 0.02347904 | Unknown |
| Grok 4.7 plan7 | 9728 | 24773 | 6659 | 0.03208376 | Unknown |
| Grok 4.7 source1 | 9728 | 36547 | 529 | 0.02758488 | Unknown |
| Grok 4.7 source1-recovery | 8832 | 27350 | 19176 | 0.05921848 | Unknown |
| Known subtotal | 99200 | 248953 | 90482 | 0.37073532 | Unknown |
