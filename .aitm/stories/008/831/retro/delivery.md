# Delivery sign-off

- Landed directly as `c51161f2c3c21b99e799a063553d75d6abdfa96c` with tree `fac24381fcf4f8d0a52643564c65deae6267840c`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47117762668) passed.

Core config now delegates exact committed regular-file checks, ref authority, commit type, and ancestry to selected Git operations. The versioned policy parsing and error outcomes remain in Core. Six legacy fingerprints retire. Independent 133 focused cases and a native literal UTF-8/tab/glob path and raw-byte plus symbolic and wrong-mode refusal probe passed.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 4,224,128 | 46,488 | 12,295 | 0:05:35 turn elapsed | Codex turn `01a23bf3-3aee-77e0-8ecb-2211c8439e38` |
| Review | 1,872,256 | 11,140 | 3,061 | 0:01:26 turn elapsed | Codex turn `01a23bf8-77bf-7853-8e00-a0b69e07b2f6` |
| **Measured subtotal** | **6,096,384 | 57,628 | 15,356** | 0:07:01 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
