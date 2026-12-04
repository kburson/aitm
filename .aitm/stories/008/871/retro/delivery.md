# Delivery sign-off

## Delivery

[Linked PR #872](https://github.com/kburson/aitm/pull/872) merged directly
to trunk as `2d2b038d0cdc889bd267c3471e8eea9943c00438` with reviewed
tree `3525ecb50e69505de06e1961829a6169059c0fd0`. Independent review,
cross-provider review, signed candidate CI, the trusted verifier and
[exact trunk CI](https://github.com/kburson/aitm/actions/runs/47258088361)
passed. The explicit shadow replay now selects its filesystem input
adapter. One legacy filesystem fingerprint retired.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Cross-provider review | 20,216 | 7,339 | 2,098 | 16.199 s | Dedicated Claude session receipt |
| Implementation, independent source review and delivery | Unknown | Unknown | Unknown | Unknown | Shared turn attribution unavailable |

Actual is **0.0045 observed agent-hours (Partial)** from the dedicated review.
New input includes cache creation. Billed cost is unknown.
