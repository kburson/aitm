# Delivery sign-off

- Landed directly as `3370e881572d0999424d18b89035d451bf480f35` with tree `a95a6aecdcfa78bae16e0ee3bdd27e656cd697f7`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47121975357) passed.

CI incident SQLite now uses an explicitly selected stdlib transaction adapter. Timeout, FULL sync, immediate begin, commit, rollback, closure and CLI error mapping survive. Native busy/rollback/durable reopen and fake selected ownership passed. Sixty-six independent focused tests and standalone uninstalled CLI checks passed. Only the precise SQLite owner changes.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Review | 4,385,664 | 14,638 | 7,122 | 0:03:01 turn elapsed | Native turn receipt `437c3db149365635` |
| Implementation | 1,539,200 | 12,442 | 2,365 | 0:01:10 turn elapsed | Native turn receipt `e59deb8b59d06c8c` |
| **Measured subtotal** | **5,924,864 | 27,080 | 9,487** | 0:04:12 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
