Legacy validation now reads up to 512 commits together while checking every parent. The installed build published the draft in 3m51s on the 5,522-commit copy. The wrong-parent test passed.

[PR #1483](https://github.com/kburson/aitm/pull/1483) merged as [a15dd97](https://github.com/kburson/aitm/commit/a15dd977ca01fe81a6ebfac13a8b5b13f2710158). [Grok 4.7 High accepted](https://github.com/kburson/aitm/pull/1483#pullrequestreview-6532542808) head `3a38490abe98aeb313f8a4b845ed01478f75f971` with no blocking findings. The merged tree matches [verified CI](https://github.com/kburson/aitm/actions/runs/52321685528). [Disconnected evidence](https://github.com/kburson/aitm/issues/1455#issuecomment-8154441766).

## Agent Cost

| Shared turn | Cached input | New input | Output | Reported USD |
|---|---:|---:|---:|---:|
| Implementation and proof | 7,596,445 | 118,292 | 12,261 | Unknown |
| Delivery | 10,488,737 | 45,735 | 13,243 | Unknown |
| Grok 4.7 High 1 | 8,832 | 18,620 | 18,452 | 0.051805 |

Partial through 2026-12-28T15:32:35.438Z UTC. Shared totals for two bugs (#1481–1482), including disconnected proof, CI waits and additive reviewer time. Count the table once across these issues. Actual is an equal allocation of 0.952 agent-hours, 0.48 h per issue. Session counter differences exclude gaps between turns and subsequent closeout. Total USD unknown.
