# Delivery sign-off

## Delivery

[Linked PR #881](https://github.com/kburson/aitm/pull/881) merged directly
to trunk as `8c8dd31e391f073407c46b5ba540c91cdadc90f3` with reviewed
tree `34000b10c976d2450d8269dc3eb8d53331941b10`. Independent source
review, cross-provider review, signed candidate CI, the trusted verifier,
and [exact trunk CI](https://github.com/kburson/aitm/actions/runs/47276175306)
passed. Ubuntu owns category reconciliation. macOS 15 and Windows Server
2025 native filesystem and wheel checks execute through their own sweep.

The [deferred receipt](deferred-native-validation.md) is linked to the
PR and story. Hosted results will be attached to that record when the
registered sweep executes. No extra native runs were dispatched.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider source review and rechecks | 40,432 | 48,825 | 10,581 | 79.218 s | Three dedicated Claude session receipts |
| Implementation, independent source review and delivery | Unknown | Unknown | Unknown | Unknown | Shared turn attribution unavailable |

Actual is **0.0220 observed agent-hours (Partial)** from the dedicated
reviews. New input includes cache creation. Billed cost is unknown.
