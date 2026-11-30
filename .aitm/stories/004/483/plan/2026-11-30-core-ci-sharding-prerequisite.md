# Core CI sharding prerequisite for EP14

The owner authorized separately reviewed CI performance work after #618 was held at the serial Core job's eight-minute limit. [PR #619](https://github.com/kburson/aitm/pull/619) preserves the complete locked pre-merge suite and splits it into one unit job and five parallel integration jobs. The final Core Python job independently recollects the suite and reconciles every shard's node IDs, phase results, plan digest, and exact merge identity. Two pilots supplied hosted Linux duration weights. The final plan placed the five longest measured modules in five different integration shards.

| Identity | Value |
| --- | --- |
| Base and first parent | `510d3e5655fd41c9247fb21a25de3da9bb78036a` |
| Head and second parent | `6931a757bd02ad7a0746107d6211ab301dacbc70` |
| GitHub synthetic merge | `1732af17d21600d6de1d25cbb7ac1cdfef14ab49` |
| Reviewed and delivered tree | `1b3e861ba2b1fccdb9cd82cb89e6579b16e2e94a` |
| Verified trunk landing | `50b7c3c8a1ff8004e6bdae40a78c240d55d8295b` |

[Repository CI 46419500880](https://github.com/kburson/aitm/actions/runs/46419500880/attempts/1) and [Core CI 46419500898](https://github.com/kburson/aitm/actions/runs/46419500898/attempts/1) passed. Core qualified 1,276 unit and 106 integration out of 1,382, with the expected Linux skip of macOS containment. Usage qualified 1,644 unit and 142 integration out of 1,786. The two strict integration ratios and 92% floors passed. Repository coverage remained 18,749/20,685 product lines and 1,060/1,133 helper lines. The final Core run took 2 minutes 48 seconds from first job start to reconciliation.

The independent Grok 4.7 draft gate-control review handled the complete 67,867-byte exact packet with zero tool calls and returned PASS. Packet SHA-256 `0bc17986c80f5d6d71300cfd73503d6e97c64916715e24eadea1d302eab6c49f`. Invocation and return were observed at `2026-11-30T12:37:43Z` and `12:42:00Z`. Those boundaries measure the service call. Provider engagement within that interval is unknown. The trusted repository verifier, run from the exact clean target base, passed with the reviewed tree at `12:42:42.234819Z`. Native readiness was observed at `12:42:45Z`. The coordinator reverified the reviewed tree and all branch gates, then GitHub recorded the merge at `12:43:17Z`. GitHub and Git confirmed ordered parents and tree at `12:43:20Z`.

[Exact trunk push CI 46421339780](https://github.com/kburson/aitm/actions/runs/46421339780/attempts/1) passed on the recorded landing. The coordinator verified the conclusion at `2026-11-30T12:48:07Z`.

| Agent and observed turn | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | ---: |
| Codex delivery | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 draft gate-control review | 2,048 | 27,116 | 15,417 | Unknown |

The coordinator will refresh the EP14 integration branch after separate exact qualification of [C19 performance PR #620](https://github.com/kburson/aitm/pull/620), then requalify #618 at its ordered position. This prerequisite is separate from the C62 product candidate and has no native lifecycle transition or implementation clock.
