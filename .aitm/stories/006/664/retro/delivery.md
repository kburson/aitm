# Delivery sign-off

- PR #748 landed directly as `50b3bd6f2583f21ad72f5845ee7cc80980b4e0b8` with tree `1881138745a666fa87d0a9d680ee8421a570974e`.
- Independent source review, signed candidate CI and the exact [trunk run](https://github.com/kburson/aitm/actions/runs/47045837525) passed.
- The installed command on Windows Server 2025 used the Windows reader to preserve LF bytes and exact NTFS casing and to refuse alternate streams and junctions. The installed-command candidate first observed 21 Git starts with zero descendants. #752 reduced the same unchanged Windows witness to 9 starts and zero descendants, verified separately in its delivery sign-off. The aggregate Git process budget remains tracked in #694. The Windows private-custody and watcher paths refuse unsupported capabilities explicitly.

- The [landed Windows dispatch](https://github.com/kburson/aitm/actions/runs/47048165634) confirmed the native count on exact trunk. Provider output recorded `2026-12-03T06:12:06.5729969Z Git 2.56.1.windows.1; 9 adapter starts, zero Git descendants`.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | Exact verification coverage is recorded above. Attributable per-turn telemetry was unavailable. |
