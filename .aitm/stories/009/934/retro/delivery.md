# Delivery sign-off

[Linked PR #935](https://github.com/kburson/aitm/pull/935) landed on
trunk as `78cbe3848e55cbbd3e9db8982c6a87e8b68bee8f` with exact tree
`262e8e0b20e3cd006c0c7a779abb3d5085cf2879`. Independent review flagged
the missing catalog entry. The corrected catalog and exact reviewed
candidate passed independent review, cross-provider review, signed CI,
trusted verification and [exact trunk CI](https://github.com/kburson/aitm/actions/runs/47299330213).
The selected filesystem preserves wake custody and exact sync order.
Three filesystem fingerprints retired.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Initial cross-provider review | 19,696 | 6,622 | 2,423 | 41.621 s | Dedicated Claude receipt |
| Corrected cross-provider review | 19,696 | 7,089 | 2,590 | 39.584 s | Dedicated Claude receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0226 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
