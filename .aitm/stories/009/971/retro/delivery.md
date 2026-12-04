# Delivery sign-off

[Linked PR #1006](https://github.com/kburson/aitm/pull/1006) delivered trunk `4963ed1173a3aadb07416eec4a4a95921d6bd4a3`
with exact tree `20366ce7efd7a11a5e9580c2303d225c4c13c82c`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47325054530)
passed. Two legacy filesystem fingerprints retired. The Linux-only dashboard fixture verified exact bounded reads, regular-file behavior, and nonblocking FIFO and leaf symlink refusal.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider review | 19,696 | 7,001 | 6,952 | 117.562 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0327 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
