# Core workspace filesystem adapter delivery

**Linked PR [#715](https://github.com/kburson/aitm/pull/715).** Direct trunk merge `6c5986d86d81bb25c0bbaaef6be54269e655dbfc` with tree `b063371311e804977c9d0ed80744b6d914d52b2b`. The parents and landed tree match the [independent review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

A native POSIX workspace adapter owns confined reads, scans and publication. Its physical witness checks final and parent symlink refusal, create-only concurrent destination preservation, parent identity and exact bytes. The workflow assertions now use a fake filesystem port. Expected-byte replacement is a checked POSIX atomic rename, with a separate read and identity check. The current adapter reports unsupported hosts without a weaker path fallback. The story qualified Darwin/APFS locally and Ubuntu through hosted CI. Windows portable qualification is covered separately.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47029505712) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47030266308)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
