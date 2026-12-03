# PR and Actions evidence transport delivery

**Linked PR [#720](https://github.com/kburson/aitm/pull/720).** Direct trunk merge `1806d5c429e548fe81837199617c4e0f85d58912` with tree `f771a9103377836565fc1e0446dd5d1e5f982ea2`. The ordered parents and landed tree match the [independent source review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

PR, scheduled and fast-story evidence readers use named REST operations. Their existing GitHub.com CLI credentials are selected explicitly. Pinned repository identity, pagination filters and page sequence, run and attempt identity, archive bounds, custody digests and offline signature verification are preserved. Deterministic fixtures cover REST and evidence logic. Three existing offline signature checks exercised real gh 2.97.0. Approved live REST qualification is a separate child.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47031303264) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47031932884)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
