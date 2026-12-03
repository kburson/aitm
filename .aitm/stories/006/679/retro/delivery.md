# Core verification process delivery

**Linked PR [#714](https://github.com/kburson/aitm/pull/714).** Direct trunk merge `50a82ef4a1021ecb955d967a69ab81ada3991a20` with tree `c78a3e42ed43f6e64e75785eee85309ab0b54ee0`. The ordered parents and landed tree match the [independent source review](../plan/source-review.md) and [trusted verification receipt](trusted-verifier.json).

The typed process adapter starts the selected executable and separately bounds stdout, stderr and execution time. It confirms quiescence for the launch process group before allowing scratch and capture disposal. When shutdown is unconfirmed it returns unavailable and keeps both locations in the diagnostic. The native tests prove exact stream bytes, selected environment, nonzero exit, timeout, output limit and same-group cleanup. Scope covers the process group the adapter creates. Detached descendants and changed credentials remain outside that scope.

Verification receipts, decision policy and admission error cases execute with deterministic adapters. C34 retains its native locked uv and offline reuse proof. macOS and the current hosted Ubuntu checks passed.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47030407937) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47031092911)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
