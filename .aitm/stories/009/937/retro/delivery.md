# Delivery sign-off

[Linked PR #942](https://github.com/kburson/aitm/pull/942) delivered exact
trunk `7767c10112d6e4da874970150b3d1996a720871b` with tree
`51ac56c08c749cd969e4c3c805df1cc140077114`. Independent review found two
missing catalog entries on the first candidate. The corrected candidate
passed signed CI, independent review, cross-provider review, trusted
verification and [exact trunk CI](https://github.com/kburson/aitm/actions/runs/47301065891).
Five filesystem fingerprints retired. The Linux scratch witness checked
nested creation and repeat refusal, and the fake checks preserved
the exact unit-floor receipt gate.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Initial cross-provider review | 19,696 | 7,421 | 3,410 | 53.327 s | Dedicated Claude receipt |
| Corrected cross-provider review | 19,696 | 7,903 | 2,664 | 35.903 s | Dedicated Claude receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0248 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
