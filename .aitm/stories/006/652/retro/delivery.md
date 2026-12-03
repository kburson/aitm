# Usage pinned Git input delivery

**Linked PR [#710](https://github.com/kburson/aitm/pull/710).** Direct trunk merge `2ff2350e6decd87810c5f3470c58e20cbbfb73e3` with tree `10a23e09ed7dfc6418db7c7d8a4a2264ba5e65db`. The ordered parents and tree match the [independent source review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

The Usage pinned-input adapter now accepts a selected absolute Git executable and a typed process seam. It preserves its default runtime, offline environment and read limits. The native fixture exercised exact binary and CRLF bytes, missing blobs and read-only workspace behavior in six Git starts on macOS with Apple Git 2.54.0. Deterministic tests cover the explicit runtime and refusal before launch. Hosted PR checks included Ubuntu and Windows portability. Broad Git version and network qualification remain owned by the corresponding stories.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47027737546) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47028365071)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
