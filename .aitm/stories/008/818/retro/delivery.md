# Delivery sign-off

- Landed directly as `16081386ad8db480a63b2a517d92f15104a6cdf7` with tree `9c3e1c9788cdfcd4697ce889b1c26a1e2d6894b5`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47109055213) passed.

Legacy manifest and usage payload read through one selected filesystem. The portable adapter preserves ordinary filename and file errors. The tracked NTFS witness exercises native exact bytes and missing-file behavior.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 1,996,928 | 26,772 | 6,368 | 0:02:41 turn elapsed | Native turn receipt `08b45bf7e362b407` |
| Implementation | 896,896 | 6,451 | 1,948 | 0:00:54 turn elapsed | Native turn receipt `22fd2e573d412c84` |
| Review | 617,728 | 8,243 | 1,275 | 0:00:34 turn elapsed | Native turn receipt `b00e6ea2a70e0808` |
| **Measured subtotal** | **3,511,552 | 41,466 | 9,591** | 0:04:10 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
