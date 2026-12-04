# Delivery sign-off

[Linked PR #1026](https://github.com/kburson/aitm/pull/1026) delivered trunk `a073509eabd9f0c28ee2348daea302d6f3e45832`
with exact tree `7b54b6890597cef0d2321c7d2bd37642e45b12ef`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47340336344)
passed. Retired the temporary allowlist after reconciling all 242 original fingerprints. The exact policy rejects legacy entries. Matched Linux outcomes preserved both 92% unit floors and the Core integration limit, with 29 authenticated timings. All 4,985 observed Linux workflow nodes passed with zero Git launches and zero failed execs. [Final acceptance](../plan/final-acceptance.md).

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider exact source and policy review | 19,696 | 12,338 | 4,641 | 81.462 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0226 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
