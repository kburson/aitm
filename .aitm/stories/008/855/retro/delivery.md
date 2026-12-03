# Delivery sign-off

- Landed directly as `abea3b3bfd2ea622a0c00f4e7ab3e0c1011d9ee6` with tree `1a9481c320dbf379a59167ffc3845579bf9fd4fb`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47127518218) passed.

The catalog matches the executable scheduled-advisory tests. The existing native tests keep their categories, while the documented fake successors cover exact bound PATCH and typed attempt responses. Full Linux and Darwin collection and 108 focused cases passed. The calibrated Linux author-candidate rerun observed zero Git starts in all 792 CI, board and dashboard workflow tests.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 5,593,600 | 28,600 | 9,063 | 0:03:58 turn elapsed | Native turn receipt `631edf8b2cbfd71e` |
| Review | 3,013,888 | 8,474 | 3,705 | 0:02:08 turn elapsed | Native turn receipt `f484385c2a6a56a9` |
| Review | 1,844,480 | 2,230 | 1,522 | 0:00:49 turn elapsed | Native turn receipt `7a8888b92d6c683b` |
| **Measured subtotal** | **10,451,968 | 39,304 | 14,290** | 0:06:56 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
