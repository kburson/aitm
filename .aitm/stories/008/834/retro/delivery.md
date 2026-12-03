# Delivery sign-off

- Landed directly as `6d0c0f5fdddf4acbe499e5c4c49b584e25e91712` with tree `aac7638fb589b7d79a33e500109f1e6a2ade5cb7`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47119287839) passed.

Usage PinnedTree avoids Git queries only when a prior read of the same pinned commit proved a non-directory ancestor. Cold reads and all native path, byte, and refusal assertions remain. Independent Apple and Homebrew Git each measured five starts in the exact native witness, with zero reported descendants. Twenty-eight focused pinned-input tests passed.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Review | 3,469,952 | 17,614 | 6,014 | 0:02:43 turn elapsed | Native turn receipt `f68b14dc80eea921` |
| Implementation | 1,056,512 | 9,953 | 2,084 | 0:00:54 turn elapsed | Native turn receipt `3afb4cbab4913927` |
| **Measured subtotal** | **4,526,464 | 27,567 | 8,098** | 0:03:38 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
