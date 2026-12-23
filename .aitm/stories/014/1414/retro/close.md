# #1414 · Signed delivery retrospective

Codex · Implementer and closure owner · Attempt 1 · 2026-12-23T03:36:31Z

[PR #1417](https://github.com/kburson/aitm/pull/1417) merged normally to trunk at 2026-12-23T03:36:21Z. I verified 195a28f239ab671d6bd342df3f09723ca07dd545, parents 19a817cc48048c13ca3826cc84cc159720dc619c and 145d62b3953bc0ad83ec941f5a350b72d3ed638a, and exact tree 1b059db3cf9587571c031a4311999f2789507284. Native admission clear. [Independent reviews](../plan/reviews/provision.md) · [Installed checks and handoff](../plan/installed-1417.md) · [Trusted verification](../plan/verified-1417.json).

Both wheels rebuilt offline from the landed commit matched the reviewed builds byte for byte. Provider SHA-256 7812280b8c00b2185de39d09bbe4394a2d8bec9c4e66fcc4d532f397ac0d90e0. Four installed Core scenarios passed again with controlled host and store. Private log SHA-256 24f8c089081332c9c49079982e16fe698f17887dccc252df909691cf8453cd1a. No production or global installation change.

A repeat-send test exposed duplicate draft dispatch. Each invocation now consumes each eligible effect once before transport. On restart only unsent effects can dispatch. Keep the journal for independent attribution. The #1412 landing constraint remains unresolved. #1176 requires independent live proof.

Estimate 4 agent-hours. Partial Actual coverage. The observed interval 2026-12-23T02:46:15Z through 2026-12-23T03:36:31Z includes CI and review waits. Numeric engagement, idle time, Codex token splits and total billing are unknown.

## Agent Cost

Partial coverage for #1414 including controlled qualification and independent reviews. Provider-reported Grok API amounts are not verified bills. The receipt totals separately include cache reads and new inputs. Reasoning is included in output. Codex splits and billable totals are unknown.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex implementation and local checks | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 plan1 | 8832 | 20717 | 8291 | 0.03250264 | Unknown |
| Grok 4.7 plan2 | 8832 | 21503 | 6613 | 0.029614 | Unknown |
| Grok 4.7 source1 | 8832 | 19285 | 13632 | 0.04242452 | Unknown |
| Grok 4.7 source2 | 2304 | 27179 | 15997 | 0.05150728 | Unknown |
| Grok 4.7 source3 | 1152 | 28576 | 14275 | 0.04874852 | Unknown |
| Known subtotal | 29952 | 117260 | 58808 | 0.20479696 | Unknown |
