# Delivery sign-off

[Linked PR #993](https://github.com/kburson/aitm/pull/993) delivered trunk `b2b237a59c01bb8c018ea1aedfc2ec8eced94f6b` with tree `bc99b6f3c29641e1477c888441225a940aee53c6`. The initial candidate failed independent review and the search-only parent issue was reproduced. The exact correction passed both review routes, native Linux inert tests, signed candidate CI, trusted verification and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47316339862). Seven legacy filesystem entries retired.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider initial candidate review | 19,696 | 8,718 | 5,840 | 99.855 s | Dedicated Claude receipt |
| Cross-provider corrected candidate review | 19,696 | 9,222 | 2,966 | 52.969 s | Dedicated Claude receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0425 observed agent-hours (Partial)**. New input includes cache creation. Billed cost is unknown.
