# #71 / PR #1164 exact source review

**FAIL. The exact candidate omits the required publisher job-to-controller SHA check.**

| Reviewed identity | Value |
| --- | --- |
| Literal parent | `codex/491-integration` |
| Base | `44049dbdcb5fd81f2b26cd190c4c6afeadcbe190` |
| Head | `3414bd95db2b734ab81072007989f4b2901405c1` |
| Tree | `796cccfb85eed767a4969d39347ac5203a97a861` |
| GitHub synthetic merge commit | `a122ddd42100c9dfdcb35b714f203a67ed10bc1e` |
| Accepted design SHA-256 | `d74e148b696fe58ba9194ab661a940557714feb0d95fae8c091e70301798a3ce` |
| Accepted plan SHA-256 | `839d36f70f8c8b3023dc72a537f60a739c1875388fcb56b58e12c9a7aeb52e90` |

## Blocking finding

`packages/aitm-core/tests/packaging/release_checker.py:272-277` checks the selected job's run ID, attempt and completion, then trusts its reconciliation and receipt-upload steps. It skips comparing the live job's `head_sha` to the exact workflow attempt's `head_sha` and records the attempt's controller as if that job proved it. The archive checks at lines 303–325 bind the receipt artifact to the producer's controller. They cannot bind the producer job to that controller or confirm the original publishing job's controller. The design requires both attempts to be confirmed against their individual controller SHA.

A read-only probe against a Git archive of the reviewed immutable head staged the verified wheel when only the original publishing job SHA differed from its attempt. The probe separately staged the wheel when only the receipt-producing job SHA differed. In both probes the original and receipt-producing attempts had distinct controller SHAs, and the receipt artifact retained its correct producer controller SHA. GitHub's exact-attempt jobs endpoint returned `head_sha` on every job in the existing ordinary CI run. The repository's trusted PR verifier already performs the corresponding comparison at `tools/ci/verify_pr.py:614-619`. [GitHub workflow jobs API](https://docs.github.com/en/rest/actions/workflow-jobs)

Compare `job["head_sha"]` to `observed["head_sha"]` before trusting the job's steps. Exercise replay across distinct, correct controllers, plus an incorrect job controller independently in each role. Restage and review the corrected exact candidate.

## Checks and limits

- Recomputed the design and plan hashes. Confirmed the exact source head/tree and queried the GitHub synthetic merge object for its matching tree and ordered parents. The retained trusted ordinary CI receipt reported pass for the same coordinates, under run `49042195423`, attempt `1`.
- Ran the checker, release workflow and wheel packaging tests on an archive of the exact candidate in an independent CPython 3.13.9 environment. 61 passed and one installed-wheel opt-in case skipped. Ordinary Core collection found 4,436 tests and excluded both explicit checker files. Direct invocation without an independent request failed with the expected `--release-manifest` and `--release-report` diagnostic. Ruff lint, Ruff format, actionlint v1.7.12 and Git diff whitespace checks passed.
- Exercised the production read adapter through authenticated GETs against existing CI evidence. Verified the canonical publisher workflow ID (`451578880`), exact attempt/job and artifact response shapes, and the size and SHA-256 of the existing ordinary evidence archive. No release action ran.
- Reviewed explicit-use collection, canonical receipt and release markers, exact tag peeling, asset roster reconciliation and byte hashing, fixed numeric asset GETs and credential stripping on the permitted CDN redirect, rechecking staged identities, installing with the C59 harness from the exact source archive and an isolated environment, and complete matching hosted reports. Found no additional source blocker. Full installed-wheel CI is a separate merge gate. Live published-wheel verification and the named reference-laptop result remain #72 work.
