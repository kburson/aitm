# Delivery sign-off

## Delivery

[Linked PR #867](https://github.com/kburson/aitm/pull/867) merged directly
to trunk as `a73eb7758d2e8a65b5a717af5d4f338e03a37e0d` with reviewed
tree `6d1191913c5c6b27470152f3bea532b5c588e3d4`. Independent review,
signed candidate CI, the trusted verifier and [exact trunk CI](https://github.com/kburson/aitm/actions/runs/47252837126)
passed. The worker supervisor owns selected Python process start and
teardown. Native signal and exit witnesses passed, and the selected
fake-backed workflow started zero Git processes. One legacy process
fingerprint retired.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Cross-provider review | 20,216 | 8,833 | 2,301 | 17.972 s | Dedicated Claude session receipt |
| Implementation, independent source review and delivery | Unknown | Unknown | Unknown | Unknown | Shared turn attribution unavailable |

Actual is **0.0050 observed agent-hours (Partial)** from the dedicated review.
New input includes cache creation. Billed cost is unknown.
