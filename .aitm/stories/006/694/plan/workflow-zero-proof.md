# Zero Git starts in Linux workflow suites

Exact landed source `abea3b3bfd2ea622a0c00f4e7ab3e0c1011d9ee6`, tree `1a9481c320dbf379a59167ffc3845579bf9fd4fb`. Local Linux arm64 observed collection, setup, call, teardown and descendants with fresh calibration. The Git executable was `/usr/bin/git` (git version 2.43.0), SHA-256 `068c11a6747b848c3ed35599f714250864d2bd94b4165d27770ce5c36e83894f`.

| Suite | Tests passed | Git starts | Failed execs | Receipt SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Core | 1891 | 0 | 0 | `5814be821c4ee1069361ce5b1a3b8c6e08c707f041c3a4252d86220594855776` |
| Usage | 2195 | 0 | 0 | `90dca4e4f8e8d9e6fa3a7e466cce1a9bd88e8d2d75db79e1e7a65d6f92f26178` |
| ci | 718 | 0 | 0 | `2a5b5c12c484182236153c2b7f4631a5d5ff64d3090ad5659fa2a2fb1b7f36ae` |
| board | 34 | 0 | 0 | `497f224c19948b787b9416f51a34a23b079483fcc8ddf203b4bfac96ba843371` |
| dashboard | 42 | 0 | 0 | `98c3bfde9a099355172e5926c0a06163bd69907c50305573034d40b0ef80b9d9` |

Core selects its unit tree. Usage, CI, board and dashboard use the exact Linux fast/slow unit IDs from the checked-in catalog. The pre-correction CI selection stopped at four stale scheduled-advisory IDs that now point to documented executable successors through #855.

The zero-workflow requirement passed for these selected Linux suites. Native integration witnesses and the combined platform budget are tracked in the [matched-source matrix](latest-witness-matrix.md).
