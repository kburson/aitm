# External call guard pickup

The [accepted rollout](../../642/plan/implementation-plan.md) and [#646 inventory](https://github.com/kburson/aitm/pull/700) authorize C02. Trunk base is `410df038e4917c2220e3b3cce5340b2956e938f1`. PR #707 targets trunk.

1. Write failing unit scenarios for import aliases, shell nesting, moved/repeated calls and exact permissions.
2. Implement a static check with literal file/symbol or job/step ownership. Require the legacy multiset to shrink against current base. Keep reviewed adapter and exact runner permissions separate.
3. Invoke from existing file checks and test using locked dependencies. Independently review the exact CI-control tree, record disposition and run the trusted verifier. Verify the direct trunk merge and post-push run before closure.
