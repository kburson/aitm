# Delivery sign-off

- PR #803 landed directly as `0131e205003d2fb71efe11ba37cb8e4198090780` with tree `8cd2d9fdc2965ccfe6a656f1e96a974075e10fda`.
- Independent review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47081768147) passed.

Two existing trunk entry points now share the pinned GitHub CLI release adapter. Tests use synthetic archives for extraction and replay, while actual offline attestation supplies the native CLI witness. Three direct legacy fingerprints retire.

A separate native Darwin arm64 bootstrap fetched the reviewed public release anonymously, verified its archive digest and selected gh 2.97.0 at mode 0700. The probe writes its generated home and state only within the owned release directory.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | Attributable per-turn telemetry is unavailable. Delivery receipts are linked above. |
