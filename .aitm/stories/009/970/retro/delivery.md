# Delivery sign-off

[Linked PR #1005](https://github.com/kburson/aitm/pull/1005) delivered trunk `1ac58d8301ede7be935409b63b266ebc01f078a2`
with exact tree `3aaa121ecc101f810fee59ddcd81119b66e9fc6b`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47324364477)
passed. Three legacy Git rows retired. The initial exact candidate failed native rewind readback; the reviewed fix passed the stale-lease, scoped ref refresh, exact retry, and symbolic alias cleanup checks under both Linux Git runtimes.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider initial review | 19,696 | 12,905 | 4,453 | 80.163 s | Dedicated review receipt |
| Cross-provider corrected review | 19,696 | 16,759 | 3,456 | 61.237 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0393 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
