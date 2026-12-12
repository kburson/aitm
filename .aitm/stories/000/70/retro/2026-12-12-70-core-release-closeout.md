# #70 Core release candidate and workflow delivery

PR #1163 merged to `codex/491-integration` at `44049dbdcb5fd81f2b26cd190c4c6afeadcbe190`. The landed tree `ebb7c65b92b0a06eb9b2ec4e1b73522a6fa962ad` matches the reviewed head and exact hosted test tree. Independent Codex GPT-6 source review accepted the repaired revision after the initial draft-asset URL finding. [Merged PR](https://github.com/kburson/aitm/pull/1163) · [Exact source review](https://github.com/kburson/aitm/blob/f0cd7a65646156af29434f20a493cf25f89d127c/.aitm/stories/000/70/plan/reviews/2026-12-12-70-exact-source-review.md) · [Exact ordinary CI](https://github.com/kburson/aitm/actions/runs/49033036036/attempts/1)

The candidate workflow produced Core 0.1.0 from synthetic source `926dab5b6cdf2fcf379f43897187f2eebfdd2ed8`. The wheel SHA-256 is `1d1ce4bdfe957d6986b2488aebc878a382777b8e2f5b86b973226175c8187696`. Both Core CI platforms qualified identical wheel and dependency-recipe bytes. The artifact ID, manifest digest, suite evidence and exact merge coordinates are retained in the [candidate receipt](2026-12-12-70-core-release-candidate.json). [Hosted candidate](https://github.com/kburson/aitm/actions/runs/49033036057) · [Installed-wheel matrix](https://github.com/kburson/aitm/actions/runs/49033036055)

Local checks included 39 passing packaging tests, one opt-in test skipped without an installed-wheel input, Ruff, actionlint, the external call guard, and a wheel built from the source distribution. An isolated install from the hosted wheel verified the CLI entry point and README metadata. The package carries a local distribution README so uv can build the source distribution, with the full tutorial in the documentation.

#71 consumes the candidate and review evidence for the read-only release checker and composed source landing. #72 owns live publication and approval of the exact landed source and wheel hash. Actual remains blank because the available story delivery events do not establish complete elapsed coverage.

## Agent Cost

| Turn | Cached input | New input | Output | Verified billed USD |
| --- | ---: | ---: | ---: | ---: |
| Author through the closeout snapshot | 26,296,448 | 179,946 | 65,050 | Unknown |
| Design and plan review, turn 1 | 578,432 | 52,665 | 5,043 | Unknown |
| Design and plan review, turn 2 | 323,712 | 4,542 | 1,551 | Unknown |
| Source review, turn 1 | 649,344 | 57,304 | 4,503 | Unknown |
| Source review, turn 2 | 473,600 | 13,240 | 3,209 | Unknown |

The [observed token records](2026-12-12-70-observed-agent-usage.json) use native Codex counters. The author snapshot precedes the end of the turn. Billed amounts were unavailable.
