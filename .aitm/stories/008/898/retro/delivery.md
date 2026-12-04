# Delivery sign-off

[Linked PR #899](https://github.com/kburson/aitm/pull/899) landed on
trunk as `18b80fa105e9eb48c2cbe87e5c5192986b684fc2`. Exact independent
and cross-provider source review, signed candidate CI, trusted
verification, and [exact trunk CI](https://github.com/kburson/aitm/actions/runs/47285048874)
passed. Four common-directory queries now use the selected repository
and retain one launch per call. Local Core reported 1,923 passed and
one platform skip. A Linux Git 2.51.2 linked checkout with an embedded
path newline confirmed exact discovery and the prior journal suffix.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider review | 20,216 | 11,054 | 2,235 | 17.324 s | Dedicated Claude receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0048 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
