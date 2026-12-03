# GitHub read transport delivery

**Linked PR [#711](https://github.com/kburson/aitm/pull/711).** Direct trunk merge `a0ba65ccb8060d27a481cea596c7c26b287a977e` with tree `b025636a7080309a4b5e43a26e1deba0e78e0f57`. The ordered parents and landed tree match the [source review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

The adapter has typed REST reads, bounded pagination, and read-only GraphQL queries with explicitly selected GitHub CLI and credentials. Numeric pagination continuations require the configured repository ID and matching resource. Provider errors, partial data, unsafe continuations, timeout, and limits use their deterministic test cases. Local Python child tests qualify process behavior. Hosted helper qualification is credentialless. Actual GitHub authentication and operations require the separately approved live fixtures.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47028627112) · [Core CI](https://github.com/kburson/aitm/actions/runs/47028627117) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47029330129)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
