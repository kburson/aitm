# Delivery sign-off

- Landed directly as `3917340973196093967efc7cd79110fac9e60bb6` with tree `239058a33aaba1c4d1c6e6982c9451af62d855f7`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47123632524) passed.

Both Core sync recovery retained-ref reads use the same selected Git adapter primitive with exact native show-ref behavior. Symbolic recovery aliases, missing/dangling errors, and workflow authorization ordering remain. The stricter installed policy path still requires a fully qualified direct ref. Independent 109 focused tests, actual direct/symbolic/missing/dangling Git and exact guard verified two retirements.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 4,135,936 | 16,706 | 7,189 | 0:03:04 turn elapsed | Native turn receipt `12d9d0426356dd51` |
| **Measured subtotal** | **4,135,936 | 16,706 | 7,189** | 0:03:04 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
