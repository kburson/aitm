# Delivery sign-off

[Linked PR #1025](https://github.com/kburson/aitm/pull/1025) delivered trunk `9eeedc8b4f7adc7f7781c9e08e8960f86baa8eef`
with exact tree `7d47ea2093ff7a37ed4f64101165bed5d519f37d`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47339021172)
passed. Selected the incremental-index native NUL path reader and preserved removal and whole-scope fallback semantics. The final fingerprint is retired and the guard now has zero legacy entries pending removal of the empty key.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider exact source review | 19,696 | 4,869 | 3,098 | 57.385 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0159 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
