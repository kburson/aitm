# #71 / PR #1164 exact source re-grade

**PASS.** The corrected candidate binds the original publishing job and the receipt-producing job to their respective workflow attempt controller SHAs before trusting either job's steps. The prior blocking finding is resolved.

| Reviewed identity | Value |
| --- | --- |
| Literal parent | `codex/491-integration` |
| Base | `44049dbdcb5fd81f2b26cd190c4c6afeadcbe190` |
| Head | `2f3b00d22ac9b04adad5d177722bc99337e8b7b0` |
| Tree | `4eed77189a6d80d0819530838c820ff3945ffffa` |
| GitHub synthetic merge commit | `fb628d4646a891d3a16cc551bb671f94ac7c781d` |
| Accepted design SHA-256 | `d74e148b696fe58ba9194ab661a940557714feb0d95fae8c091e70301798a3ce` |
| Accepted plan SHA-256 | `839d36f70f8c8b3023dc72a537f60a739c1875388fcb56b58e12c9a7aeb52e90` |

The exact delta from the failed `3414bd95` review changes the shared publisher-attempt predicate and its fixtures. At `packages/aitm-core/tests/packaging/release_checker.py:275`, the job's `head_sha` must match the attempt's authenticated `head_sha`. Both roles use that predicate before the checker inspects job step evidence. The displayed proof retains each controller separately. The receipt artifact still has its own producer SHA check.

The replay fixture at `packages/aitm-core/tests/packaging/test_release_checker.py:212` presents distinct authentic controller SHAs and verifies both outputs and the staged payload. The parameterized fault fixture at line 267 changes one job SHA at a time and checks for the controller diagnostic and an absent staging directory. An independent probe repeated each fault by substituting the opposite role's actual controller SHA, then confirmed successful replay with three distinct original, receipt-producing, and observer controller SHAs.

The corrected immutable archive passed 63 focused checker, wheel, and publisher workflow tests in a separate locked CPython 3.13.9 environment, with one intentional installed-wheel opt-in skip. Ruff lint, Ruff format and Git diff whitespace checks passed. GitHub returned the matching synthetic tree and ordered parents. The freshly verified ordinary trusted CI receipt binds the same candidate and literal base to run `49043763527`, attempt `1`. Core Python and hosted checker fixtures are recorded as passed.

This re-grade covers the prior finding and its exact delta. The separate full hosted installed-wheel matrix remains a merge gate. No live release workflow or installed qualification was dispatched in this review. Published-product qualification remains #72 work.
