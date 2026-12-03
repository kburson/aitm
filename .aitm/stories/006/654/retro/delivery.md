# TIA Git adapter delivery

**Linked PR [#712](https://github.com/kburson/aitm/pull/712).** Direct trunk merge `518e6de03c0c54bfa5222ec5defba94d070e7e63` with tree `7ef2e6d83d524657c60ee99a697c1851aa34129f`. The parents and tree match the [independent source review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

TIA repository discovery, pinned snapshot and probe now share a bounded selectable Git adapter. The existing seeded endpoint witness is explicitly in the hosted helper target. It verified exact commit, tree, blob and diff, with eight direct starts and no Git descendants on macOS Apple Git 2.54.0. Fake tests preserve policy and distinguish unsupported offline flags and unusual pathname bytes.

The first exact trunk run failed in the unchanged monitor snapshot fixture. Failed jobs were rerun on the same landed SHA. Attempt 2 passed the Python and collection gates, with no source or test edits between runs.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47032040008) · [Exact trunk CI, attempt 2](https://github.com/kburson/aitm/actions/runs/47032851703/attempts/2)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
