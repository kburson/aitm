# Delivery sign-off

- PR #815 landed directly as `486637e923db35f501806c4992f1db0c0b1b85c3` with tree `93a1d8c3287ff7450920007c3ba72ff5e16447c4`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47091701278) passed.

Restore acknowledgment queue enumeration now uses the filesystem that owns the pinned directory. Fake-backed validation covers disappearance and existing workflow refusal paths. Existing native backup and restore witnesses still exercise the filesystem contract.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | Attributable per-turn telemetry is unavailable. Delivery receipts are linked above. |
