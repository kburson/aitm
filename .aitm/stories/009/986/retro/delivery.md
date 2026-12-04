# Delivery sign-off

[Linked PR #1017](https://github.com/kburson/aitm/pull/1017) delivered trunk `0a1ce94d2c2c336cf649b6ae33268a97232d3a78`
with exact tree `7bd542534c27275e23b04ec1fffb7c3fe3884de7`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47333468388)
passed. Selected the trusted receipt writer and retired one exact filesystem fingerprint. The new test checks native line endings and exact UTF-8 bytes. Both fresh reviews passed after the initial LF assumption was corrected. The delivered base verifier authenticated the corrected reviewed tree.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Initial cross-provider review | 19,696 | 4,723 | 4,365 | 66.739 s | Dedicated review receipt |
| Cross-provider review of corrected byte assertion | 19,696 | 4,727 | 3,805 | 60.822 s | Dedicated review receipt |
| Cross-provider full exact-delta review | 19,696 | 4,851 | 4,214 | 66.351 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0539 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
