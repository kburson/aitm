# EP13 aggregate qualification hold

The coordinator verified the hold at `2026-11-29T16:40:29.774+00:00`. Aggregate [PR #605](https://github.com/kburson/aitm/pull/605) is open and draft. #482 is Dev at rank 130. #48 is In review at rank 60 after separately reviewed C41 integration delivery. The six earlier children are Closed as Completed and Done. The exact order is #77, #608, #45, #46, #47, #49 and #48. [Exact composition](2026-11-29-pr-605-qualification-hold-composition.json) · [Native and hosted readback](2026-11-29-pr-605-qualification-hold.json).

Git verified base `9ea3f1268e0ae09619be1bba5104fcd72cab99a7`, source `be8557d1e104718688cdf014c676513a4594ef49`, synthetic merge `21ac4fb38662bfb86995073e91b0b7d8c6f306fa`, ordered parents matching base and source, and tree `9930066497ca5440ecee371da446689fe67f0fb5`. [Repository CI](https://github.com/kburson/aitm/actions/runs/46282816273/attempts/1) passed on this candidate. The required hosted Core job uses an eight-minute cap. All three attempts reached the full-collection floor and the first 5% progress line before cancellation. The logs do not identify an individual failing test.

| Core CI attempt | Started UTC | Completed UTC | GitHub conclusion |
| --- | --- | --- | --- |
| [1](https://github.com/kburson/aitm/actions/runs/46282816289/attempts/1) | 2026-11-29T16:13:52Z | 2026-11-29T16:22:07Z | Cancelled |
| [2](https://github.com/kburson/aitm/actions/runs/46282816289/attempts/2) | 2026-11-29T16:22:27Z | 2026-11-29T16:30:42Z | Cancelled |
| [3](https://github.com/kburson/aitm/actions/runs/46282816289/attempts/3) | 2026-11-29T16:31:21Z | 2026-11-29T16:39:36Z | Cancelled |

The hosted Linux collections were Core 1,263 unit + 106 integration = 1,369, and Usage 1,644 + 142 = 1,786. Both meet the 92% floor and the strict integration share. The exact aggregate passed 1,368 Core tests with one platform skip and passed the tooling check in the [local Linux diagnostic](2026-11-29-pr-605-qualification-hold-exact-core-linux-diagnostic.txt). The [Linux](2026-11-29-pr-605-qualification-hold-linux-composed-proof.txt) and [macOS](2026-11-29-pr-605-qualification-hold-macos-composed-proof.txt) composed proof runs passed the delivery path and the managed target recovery case. Local and leaf results are supporting evidence. Readiness requires a successful separate hosted Core run for #605.

The #48 and #482 timing receipts record attributable activity, passive waits and gaps. A resumed capture must begin from the next observed authorized scope boundary to avoid double counting. Native Actual projection is due at closeout. This checkpoint records a manual qualification hold. Runtime transition and implementation clock are both false.
