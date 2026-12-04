# Delivery sign-off

## Delivery

[Linked PR #869](https://github.com/kburson/aitm/pull/869) merged directly
to trunk as `36194e35b24eb494455b5e4cd08528e736dc08d8` with exact tree
`95f5702ae63933da333a9db3064cc88d2da2cc29`. Independent exact review,
cross-provider source review, signed CI and the trusted verifier passed.
[Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47256719410)
and the [exact-trunk Darwin gate](https://github.com/kburson/aitm/actions/runs/47256721799)
passed. The observer proved four calibration execs including two late
descendants and counted five Git starts in the existing G02 witness.
The [matched feature matrix](../../../006/694/plan/hosted-darwin-matched-matrix.md)
remains over budget under #694.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Cross-provider first review | 20,216 | 16,592 | 20,369 | 160.823 s | Claude turn receipt |
| Cross-provider refresh | 36,806 | 22,532 | 666 | 5.410 s | Claude turn receipt |
| Implementation, independent exact source review and delivery | Unknown | Unknown | Unknown | Unknown | Shared turn attribution unavailable |

Actual is **0.0462 observed agent-hours (Partial)** from the two review
turns. New input includes cache creation. Billed cost is unknown.
