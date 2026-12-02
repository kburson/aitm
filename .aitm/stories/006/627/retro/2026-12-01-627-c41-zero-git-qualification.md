# C41 managed delivery recovery qualification

C41 uses seeded Git objects, worktree observations, and strict process responses. The workflow drives the production CLI promotion and managed delivery routes, canonical shared claim publication, expected-old target CAS, fence receipt and recovery-ref transaction, exact reflog reconciliation, and once-only verified proof publication. The two Core unit cases cover the lost acknowledgement after a successful CAS and the interference that preserves historical proof behind a checkout fence.

## Coverage-off samples

The matched serial samples used the same locked non-editable Core environment and observer on macOS 26.6.2 (25G83) arm64, Python 3.13.9, pytest 9.2.0, Git 2.42.1, and uv 0.10.6. The test subprocess environment used credential-free homes, refused GitHub transport, and a localhost/Unix-socket-only network sandbox. The legacy timing overlaps independent plan preparation. Each replacement sample ran before the next test replay started.

| Sample | Setup (s) | Call (s) | Teardown (s) | Pytest wall (s) | Harness wall (s) | Direct Git | Descendant Git |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy workflow | 0.000614 | 148.235611 | 0.000215 | 149.47 | 149.91 | 9,428 | 279 |
| Replacement 1 | 0.001193 | 0.118367 | 0.000227 | 0.47 | 0.731 | 0 | 0 |
| Replacement 2 | 0.001217 | 0.125470 | 0.000277 | 0.38 | 0.603 | 0 | 0 |
| Replacement 3 | 0.001376 | 0.113713 | 0.000234 | 0.37 | 0.622 | 0 | 0 |

The legacy node was the only case over five seconds. It performed all observed Git launches during the pytest call, which includes its fixture construction. The Python audit recorded 9,430 launch attempts in the legacy sample, including two non-Git attempts. The replacement audit recorded zero process launch attempts across collection, setup, call, and teardown. The legacy Git-exec denial control failed at its first Git request and the replacement control passed both cases. Trace2 and Python audit visibility depends on inherited context or known process boundaries. Native renamed executables clearing both contexts and command stdin fall outside that observation.

## Locked Core unit-only coverage

The before run passed 1,406 and the after run passed 1,408. Coverage.py 7.17.2 applied the same product-source mapping and kept each data set separately. C41 timings and the local Core collection and tooling checks did not enable coverage. Both packages continue to use the existing hosted coverage policy.

| Metric | Before | After | Covered difference |
| --- | ---: | ---: | ---: |
| Lines | 12,359 / 18,178 | 12,827 / 18,178 | +468 |
| Branches | 3,112 / 5,888 | 3,240 / 5,888 | +128 |

Eight local Core tooling cases passed. The whole local Core product collection rose from 1,506 to 1,507 unique nodes. The matched migration adds two unit controller cases and removes one live workflow integration node.

## Exact draft qualification

Draft #628 head `dbe42bd5d13e56b084a9ad03c91bfb4890261b82` against base `a506d168498595d62bb7cc8ca36ad869e87065cd` tested as merge `da0ac149ef41f286d5deb26b9c97e8841ec37516` and tree `f4b5212ed2bd78b0dd43cc0ad27e273e62b544e7`. Hosted Core collected 1,408 unit and 99 integration tests across five integration-only lanes, an integration share of 6.57%. Hosted Usage collected 1,644 unit and 142 integration tests, an integration share of 7.95%. Both unit floors and strict integration caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46792802737) · [Core CI](https://github.com/kburson/aitm/actions/runs/46792803070)

Independent Grok 4.7 exact source review returned PASS on the initial round. The trusted verifier from the exact base held before disposition because the aggregate PR changes gate controls. With the accepted exact tree supplied, the verifier passed against the authenticated signed run.

The C26 workflow still launches installed Git. Its fresh run on this same candidate observed 9,012 direct and 346 descendant starts in 164.68 seconds, so it alone exceeds the suite budget. #627 remains in Dev and #628 remains draft.

- [Accepted plan and original baseline](https://github.com/kburson/aitm/blob/90b3ba6900ff0400b855fbb6d7da8ed74c98e9f1/.aitm/stories/006/627/plan/2026-12-01-627-c41-plan.md)
- [Per-node phases](../attachments/2026-12-01-627-c41-qualification/c41-node-timings.csv) and [local receipt](../attachments/2026-12-01-627-c41-qualification/c41-local-evidence.json)
- [Before unit coverage](../attachments/2026-12-01-627-c41-qualification/c41-unit-coverage-before.json.gz) and [after unit coverage](../attachments/2026-12-01-627-c41-qualification/c41-unit-coverage-after.json.gz)
- [Hosted evidence](../attachments/2026-12-01-627-c41-qualification/c41-hosted.json), [source review](../attachments/2026-12-01-627-c41-qualification/c41-review-source-initial.json) and [trusted verifier](../attachments/2026-12-01-627-c41-qualification/c41-verifier.json)
- [UTC timing and waits](../attachments/2026-12-01-627-c41-qualification/c41-engagement.json)
