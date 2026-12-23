# #1402 · Independent refinement review

2026-12-23 UTC · Primary registration unavailable (APR_PRIMARY_AUTHORITY_UNAVAILABLE). Approved private Grok 4.7 fallback, separate single-turn sessions without tool calls, web or memory. Verified successful end turns, one model call per receipt and token arithmetic. No implementation or operational approval.

| Round | Decision | Document SHA-256 | Private receipt SHA-256 |
|---|---|---|---|
| 1 | [Design](../design/adoption.md) accepted | 46df3f3c66ea734ea43785f196c03180bd582fb92a7025623b76687178b497e0 | 0efa13a8759f3d3beb392141b11204e5d0a3ed2c67fb0ac44725df77d6ff20ab |
| 1 | Initial plan changes requested | cf4d38854dc5d8355abcc337a2faf171983a64b7d7de154085c56d765c976d3d | Same call |
| 2 | [Local plan and JIT](local.md) accepted after specifying the independent order check, terminal_required and in-memory journal | 02e8367ed19d61c5bb54eeaa6536fb166553a881ac0f130899ca49d222bf6377 | f981d8ab4eff6c25275f93734893be58167aff3c3f170927f3f96c64323e09bc |
| 3 | [Local evidence](results.md) accepted within fixture limits | f6d1ce4ecd55264bf70106ef14bea5211fba013096cfc8f8adbc96327b6529b6 | c37f7487d1110750590b1dd811936bfdc755e7b41154de8782603949dbe8c0fa |

The disconnected inventory at 33c9b9517874ff55121fbb2520e58390ca38955d counted 810 headers, 9600 records, 9597 mapped events, 1444 dependencies and 747 parent links. The only mapping holds were 52 issuance sources for #470–#521. This snapshot predates the split and cannot authorize a switch.

## Agent Cost

Partial Actual only. Engagement and idle time unknown. Provider-reported new input excludes separately reported cache reads. Output includes reasoning.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex refinement | Unknown | Unknown | Unknown | Unknown | Unknown |
| Design and plan | 9728 | 14253 | 10135 | 0.0320212 | Unknown |
| Revised plan | 9728 | 11855 | 5527 | 0.02099024 | Unknown |
| Evidence | 2304 | 22109 | 10530 | 0.036907 | Unknown |
| Known subtotal | 21760 | 48217 | 26192 | 0.08991844 | Unknown |

## Offline coordination · Round 4

Independent XPR accepted the [offline parent plan and JIT](offline.md), SHA-256 9479478a409ef3643484827819552e3503c98270f8d5feccfec7a4ec53964f7c. Same private Grok 4.7 route. Receipt 94f7448d8d825c4b3390366ff3edb6901e1c5aa23f7d12ff1abeadee16f1ee73. One successful model call. The separate #1420 plan received changes requested for binding, remote observer and explicit checklist. Attribute this combined review once here.

| Activity | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Joint parent and child review | 1664 | 21623 | 6618 | 0.02848724 | Unknown |
| Cumulative known subtotal | 23424 | 69840 | 32810 | 0.11840568 | Unknown |

Verified native children, Project ranks 10, 20 and 30, corresponding blockers, and [board reconciliation](https://github.com/kburson/aitm/actions/runs/51253468480). At 6f89a1754 the disconnected preview mapped 813 headers, 9608 records, 9605 mapped events, 1446 dependencies and 750 parent links. Same 52 issuance holds. Only derived board projection changed through a552de11a. Rerun against any proposed freeze.
