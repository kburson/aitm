# C35 captured verification qualification

The C35 integration test uses seeded Git refs and tree bytes while exercising the real CLI routes, loopback fixture wheel, locked provisioning, sealed checkout-free source export, offline uv and Python process, admission, logs, receipts and retained manifest handling. It verifies that the first prepare downloads the dependency, the passing child reads the exact committed source and writes only to its separate scratch, and the second verified source fails with child exit 7 after a successful second prepare and endpoint shutdown. The unavailable contained assurance case deterministically returns unavailable with lane-probe pending and leaves the planning tip and two recorded starts intact. C35 stays in integration and no production, adapter test, or CI policy file changed.

[Exact accepted plan](../plan/2026-12-01-627-c35-plan.md) · [C21 baseline qualification](https://github.com/kburson/aitm/blob/e04562356276a2e65e4694120649bd1ce23cd535/.aitm/stories/006/627/retro/2026-12-01-c21-zero-git-qualification.md)

## Coverage-off timings and process starts

The matched serial runs used macOS 26.6.2 build 25G83 on arm64, Python 3.13.9, pytest 9.2.0, uv 0.10.6, Git 2.42.1, and the same locked Core package environment in separate checkouts. Both used the same observer, credential-free homes, refused GitHub transport, and a network sandbox allowing localhost and Unix sockets. Fixture virtualenv Python audit injection and coverage were disabled on both sides. The legacy run overlapped planning and candidate environment setup, while the matched samples did not overlap another test suite. Observed host load went from 6.48 to 9.61 in the legacy run and from 12.47 to 11.63 in the replacement samples using the one-minute average. Wall times include observation overhead.

| Sample | Setup (s) | Call (s) | Teardown (s) | Phase sum (s) | Node wall (s) | Pytest wall (s) | Harness wall (s) | Direct Git | Descendant Git |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy C35 | 0.998689 | 186.999865 | 0.000345 | 187.998898 | 188.005301 | 188.290000 | 188.518379 | 11,056 | 382 |
| Replacement 1 | 0.015365 | 2.017970 | 0.000272 | 2.033608 | 2.037763 | 2.420000 | 2.616825 | 0 | 0 |
| Replacement 2 | 0.012742 | 1.945000 | 0.000295 | 1.958037 | 1.962857 | 2.190000 | 2.374219 | 0 | 0 |
| Replacement 3 | 0.024588 | 1.981471 | 0.000341 | 2.006400 | 2.011192 | 2.230000 | 2.427109 | 0 | 0 |

Top-level Git starts equal audited Python Git attempts in the legacy sample. All 11,438 instantiated Git sessions were attributed to the same node, including 43 setup starts and 11,395 call starts. This total matches the C35 retry in the earlier separately measured full baseline. All matched replacements recorded zero direct and zero descendant Git starts. The 35 observed process attempts in each replacement were allowlisted uv calls during the test call phase. The test guard stays active through fixture teardown. A separate full-process sandbox run denied known Git and Git-helper executable names across collection, setup, call, teardown, and descendants. Under that profile the legacy case hit a denied Git exec during setup and the replacement passed. Trace2 and argv observation do not capture batch stdin or opaque non-Git native descendants. A renamed executable with cleared audit and Trace2 context is outside the observers' reach. Authenticated checkout, metadata readback and attestation are operational steps outside the pytest process budget.

[Per-node timing, including summed phases and node wall](../attachments/2026-12-01-627-c35-qualification/c35-node-timings.csv) · [UTC and sample details](../attachments/2026-12-01-627-c35-qualification/c35-local-evidence.json) · [Sanitized legacy Git argv](../attachments/2026-12-01-627-c35-qualification/c35-before-git-argv.jsonl.gz) · [Process attribution](../attachments/2026-12-01-627-c35-qualification/c35-process-attribution.json)

## Core unit-only line and branch coverage

Fresh before and after locked Core unit runs each passed all 1,406 unit tests with Coverage.py 7.17.2. Both covered the same line and branch positions across all 163 reported product files. Each calculation preserves its own coverage data and selected the same source and test roots. Local C35 timing and full Core integration ran with coverage disabled.

| Product scope | Before lines | After lines | Before branches | After branches |
| --- | ---: | ---: | ---: | ---: |
| Core package | 12,359 / 18,178 (67.99%) | 12,359 / 18,178 (67.99%) | 3,112 / 5,888 (52.85%) | 3,112 / 5,888 (52.85%) |
| `verification/capture.py` | 69 / 223 (30.94%) | 69 / 223 (30.94%) | 11 / 80 (13.75%) | 11 / 80 (13.75%) |
| `verification/lanes.py` | 52 / 59 (88.14%) | 52 / 59 (88.14%) | 5 / 8 (62.50%) | 5 / 8 (62.50%) |
| `verification/provision.py` | 107 / 305 (35.08%) | 107 / 305 (35.08%) | 11 / 106 (10.38%) | 11 / 106 (10.38%) |
| `verification/receipts.py` | 73 / 81 (90.12%) | 73 / 81 (90.12%) | 9 / 14 (64.29%) | 9 / 14 (64.29%) |
| `verification/run.py` | 98 / 108 (90.74%) | 98 / 108 (90.74%) | 15 / 22 (68.18%) | 15 / 22 (68.18%) |
| `cli/test.py` | 17 / 19 (89.47%) | 17 / 19 (89.47%) | 0 / 0 | 0 / 0 |
| `cli/test_prepare.py` | 0 / 45 (0.00%) | 0 / 45 (0.00%) | 0 / 4 (0.00%) | 0 / 4 (0.00%) |
| `cli/doctor.py` | 0 / 24 (0.00%) | 0 / 24 (0.00%) | 0 / 4 (0.00%) | 0 / 4 (0.00%) |
| `setup/doctor.py` | 24 / 104 (23.08%) | 24 / 104 (23.08%) | 0 / 36 (0.00%) | 0 / 36 (0.00%) |

[Before per-file coverage](../attachments/2026-12-01-627-c35-qualification/c35-unit-coverage-before.json.gz) · [After per-file coverage](../attachments/2026-12-01-627-c35-qualification/c35-unit-coverage-after.json.gz) · [Local lane receipts](../attachments/2026-12-01-627-c35-qualification/c35-full-core-runs.json)

The owner approved running the existing hosted repository CI coverage as configured for #627. Its Usage shards still run the current hosted coverage policy. Keep unit-only coverage distribution as a measurement constraint for follow-up after #627. This report's local before/after values exclude integration and hosted results.

## Exact qualification

Draft #628 head `496a83c458062a1f91381a540d39c6d0737ed643` at base `a506d168498595d62bb7cc8ca36ad869e87065cd` tested as synthetic merge `08a68454de68e0ca3abe0c3149b1ce312430532f` and tree `7192068206b0c7974fb72106fbe9b3897b93c1c6`. Repository CI and Core CI passed independently. Core collected 1,406 unit and 100 integration cases (6.64% integration). Usage collected 1,644 unit and 142 integration cases (7.95% integration). Both enforced unit floors and the strict below-8% integration limit passed. The five Core lanes and C35 integration assignment carry forward. Grok 4.7 accepted the exact revised plan on the single recovery and independently accepted the exact hosted draft source on the initial attempt. The trusted verifier ran from the exact target base and passed the signed repository gate against the reviewed tree. [Repository CI](https://github.com/kburson/aitm/actions/runs/46788797397) · [Core CI](https://github.com/kburson/aitm/actions/runs/46788797498)

Local coverage-off Core integration recorded 99 passes and 1 platform skip. The platform skip was `packages/aitm-core/tests/integration/test_c37.py::test_linux_containment`. The first local tooling attempt exposed an editable-install difference. The non-editable locked retry passed all eight tooling cases, and the before/after timing and coverage reported above use comparable non-editable package installs. The full local integration replay used the locked editable install for its unchanged neighboring tests. The final C35 node also passed the matched and Git-denied checks in the locked non-editable install. Hosted Linux used the workflow's non-editable setup unchanged.

The coverage-off replay of the 100 local Core integration cases still observed 114,693 direct and 5,086 descendant Git starts across other workflows. The suite-wide 100-start ceiling remains open, so #627 remains in Dev and #628 remains draft.

- [Plan review initial verdict](../attachments/2026-12-01-627-c35-qualification/c35-plan-review-initial.json) and [accepted recovery verdict](../attachments/2026-12-01-627-c35-qualification/c35-plan-review-recovery.json)
- [Hosted readback](../attachments/2026-12-01-627-c35-qualification/c35-hosted.json), [exact source review](../attachments/2026-12-01-627-c35-qualification/c35-source-review-initial.json), and [trusted exact-base verifier](../attachments/2026-12-01-627-c35-qualification/c35-verifier.json)
- [UTC engagement and wait evidence](../attachments/2026-12-01-627-c35-qualification/c35-engagement.json)
