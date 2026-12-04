# Delivery sign-off

[Linked PR #998](https://github.com/kburson/aitm/pull/998) delivered trunk `0a73ad743086019ff1207825dd8c9ceea0ae47df`
with exact tree `1643710ec93ac52897535d06fb03b4b0ca6dc693`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47318032213)
passed. Private monitor configuration and inbox migration retired two filesystem rows, using exact existing no-follow and pinned descriptor operations. Offline Linux verified search-only input and missing inbox behavior.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider source review | 19,696 | 9,149 | 4,089 | 64.100 s | Dedicated review receipt |
| Cross-provider exact adapter confirmation | 19,696 | 4,320 | 643 | 8.822 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0203 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
