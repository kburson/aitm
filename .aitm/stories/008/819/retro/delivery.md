# Delivery sign-off

- Landed directly as `a7b48b724af01624cbbf8cfeeb3827908154b29b` with tree `ac8b1e28b39e1fa60749f8df4fa34f813541b1bc`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47106406874) passed.

The trusted replay adapter owns regular control reads. Native evidence covers exact bytes and symlink refusal. Local/provider comparisons and unsupported host behavior are covered with credentialless fixtures.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 2,225,792 | 29,328 | 8,739 | 0:04:01 turn elapsed | Native turn receipt `bd76bce803074aab` |
| Review | 680,448 | 85,062 | 1,791 | 0:00:52 turn elapsed | Native turn receipt `dc108fd7fdb75dda` |
| **Measured subtotal** | **2,906,240 | 114,390 | 10,530** | 0:04:53 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
