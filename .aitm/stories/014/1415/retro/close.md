# #1415 · Signed delivery retrospective

Codex · Implementer and closure owner · Attempt 1 · 2026-12-23T04:10:17Z

[PR #1418](https://github.com/kburson/aitm/pull/1418) merged normally to trunk at 2026-12-23T04:10:08Z. I verified 2c4ce949be8032b184e0e74c2d11653437c16e1b, parents 195a28f239ab671d6bd342df3f09723ca07dd545 and 2808665443d1784a4caac4598360307026510496, and exact tree 4c151ca4f6acd2510f0556eaffbca852098630db. Native admission clear. [Independent reviews](../plan/reviews/retire.md) · [Installed checks and handoff](../plan/installed-1418.md) · [Trusted verification](../plan/verified-1418.json).

Both wheels rebuilt offline from the landed commit matched the reviewed builds byte for byte. Provider SHA-256 ee1e13fddff5fc956a3e1c691c293d5b4a7a75356ee65ef2e179e10150c976ac. Twenty installed Core scenarios passed again with controlled host and store. Private log SHA-256 75cbcb2398db1fc3674d0f217946f95cfd30fc5d8309dfe29d5f5d30a1ae842f. No production or global installation change.

An early moved-source fixture reused the original OID. The corrected movement control blocks cleanup after close. A sent effect needs both the original journal and current observation. Keep automatic landing disabled after #1412. #1176 still requires independent live proof.

Estimate 4 agent-hours. Partial Actual coverage. The observed interval 2026-12-23T03:37:22Z through 2026-12-23T04:10:17Z includes CI and review waits. Numeric engagement, idle time, Codex token splits and total billing are unknown.

## Agent Cost

Partial coverage for #1415 including controlled qualification and independent reviews. Provider-reported Grok API amounts are not verified bills. The receipt totals separately include cache reads and new inputs. Reasoning is included in output. Codex splits and billable totals are unknown.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex implementation and local checks | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 plan1 | 8832 | 21924 | 17158 | 0.05141208 | Unknown |
| Grok 4.7 plan2 | 8832 | 23225 | 7284 | 0.0321538 | Unknown |
| Grok 4.7 source1 | 8832 | 18730 | 16231 | 0.04734908 | Unknown |
| Known subtotal | 26496 | 63879 | 40673 | 0.13091496 | Unknown |
