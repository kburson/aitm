# C20 test migration and exact draft qualification

Draft #628 head `51455258318ea76d07be046ca6b6495061a8f764` at base `a506d168498595d62bb7cc8ca36ad869e87065cd` tested as merge `a0e647499608c07c3a6280fa0246a78966a061e9` and tree `3805a07a790b3082467cf1c5ed42d988216eca9a`. The C20 delta modifies only Core tests and test support. Seven guarded workflow nodes replace the old integration node. Thirteen additional unit nodes exercise the exact identity-related process contracts with stubbed replies. Shared reservation, lost-ack reconciliation, fenced retry, stale source refusal, atomic ownership and one-send semantics still run through the production authority, mutation, planning validation and publisher. [Accepted plan](../plan/2026-12-01-c20-adapter-only.md)

## Same-machine C20 comparison

The before sample ran the old integration file in the preserved baseline checkout at `15ae867bfe41e2df6f5d348fe639e70d962e69bc`. Three after samples ran the new workflow file in the candidate checkout. They used the same macOS arm64 machine, Python 3.13.9, Git 2.42.1, pytest 9.2.0, Coverage.py 7.17.2, serial pytest, isolated homes, GitHub refusal stub, sandbox, Git Trace2 and Python process audit. Fixture virtualenv injection was disabled in both matched selections. Only the after unit run has Core's unit process/network guard. The test files and normal fixture work intentionally differ. Runs did not overlap another full measurement. Small implementation and verification commands ran while the before sample was active. The instantaneous load before the old run was unrecorded. The one-minute load sample across the three after runs was 6.19 to 7.54. These are instrumented timings. The earlier full-suite samples ran with substantially different concurrency.

| Sample | Nodes | Setup sum (s) | Call sum (s) | Teardown sum (s) | Phase sum (s) | Pytest wall (s) | Harness wall (s) | Direct Git | Descendant Git |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before workflow | 1 | 1.049292 | 242.215896 | 0.000334 | 243.265522 | 243.570000 | 243.958150 | 13135 | 508 |
| After workflow 1 | 7 | 0.006888 | 0.150669 | 0.000989 | 0.158546 | 0.420000 | 1.069770 | 0 | 0 |
| After workflow 2 | 7 | 0.006215 | 0.148925 | 0.000857 | 0.155997 | 0.420000 | 0.713074 | 0 | 0 |
| After workflow 3 | 7 | 0.006634 | 0.151527 | 0.001154 | 0.159315 | 0.420000 | 0.722496 | 0 | 0 |
| After adapter | 13 | 0.013710 | 0.012751 | 0.001515 | 0.027976 | 0.230000 | 0.505737 | 0 | 0 |

The legacy run had 43 Git starts in setup and 13,600 in call. All three workflow samples and the adapter sample had zero Python external launch attempts and zero Trace2 starts across collection, setup, call, teardown and observed descendants. The tests use only the fixture issuer. GitHub egress was blocked by the matched sandbox and the `gh` transport was stubbed. The per-node CSV and sanitized legacy argv preserve the measured timings and process attribution. Trace2 records argv and session nesting. Pipe stdin stays outside Trace2.

## Comparable coverage

Coverage is the union of executed lines and branches. Scoped results read the same production file from the same Core source denominator. The old workflow incidentally exercised refresh, continuity and draft authoring as it built real fixture state. The new workflow replaces those fixture paths with typed in-memory observations and preseeded draft bytes. In the C20-only package scope this removed 254 observed lines from fetch alone. The focused identity module exercised every previously observed line and added targeted readback and CAS error handling.

| Actual measured selection | Lines | Branches |
| --- | ---: | ---: |
| Before C20 only, identity.py | 285 / 388 (73.45%) | 89 / 156 (57.05%) |
| After C20 workflow only, identity.py | 294 / 388 (75.77%) | 97 / 156 (62.18%) |
| After C20 workflow plus adapter cases, identity.py | 301 / 388 (77.58%) | 104 / 156 (66.67%) |
| Before C20 only, all Core files | 4,194 / 18,178 (23.07%) | 468 / 5,888 (7.95%) |
| After C20 workflow plus adapter cases, all Core files | 3,887 / 18,178 (21.38%) | 357 / 5,888 (6.06%) |
| Previous uncapped local combined Core | 16,372 / 18,178 (90.06%) | 4,477 / 5,888 (76.04%) |
| Updated uncapped local combined Core | 16,388 / 18,178 (90.15%) | 4,490 / 5,888 (76.26%) |
| Updated local Core unit | 11,856 / 18,178 (65.22%) | 2,962 / 5,888 (50.31%) |
| Updated local Core integration | 14,237 / 18,178 (78.32%) | 3,308 / 5,888 (56.18%) |
| Historical local Usage baseline | 18,687 / 20,685 (90.34%) | 5,533 / 7,100 (77.93%) |
| Updated hosted Linux Usage | 18,749 / 20,685 (90.64%) | 5,587 / 7,100 (78.69%) |

The updated full Core run reconciled 1,496 passing product cases and one platform skip. All eight Core tooling tests passed. It used the locked Core environment and branch coverage with subprocess collection. Five integration shard assignments came from the unchanged planner. C34 and C35 executed separately with loopback wheel downloads enabled. C36 ran separately with its own macOS sandbox and a credential-free outer environment. Core tooling ran in its own lane. The recorded platform skip is C37's Linux namespace check. Coverage scope, report denominators and package path mapping match the earlier Core baseline. The earlier full baseline combined its primary samples and successful retries and overlapped Usage and repository tooling. The updated Core run did not repeat a second full local Usage run. The exact hosted repository workflow ran the Linux Usage suite and gives its own platform-specific coverage.

## Hosted gates and disposition

Separate repository CI `46711916386` and Core CI `46711916696` passed on the exact synthetic merge. Core collected 1,395 unit and 102 integration cases (6.81% integration). Usage collected 1,644 unit and 142 integration cases (7.95% integration). The independent Grok 4.7 source review accepted the exact head, base, merge and tree with zero tool calls on recovery. The initial review ended without a verdict when the CLI omitted part of the packet. The trusted verifier from the declared base returned PASS for the same reviewed tree. No shard change was made. [Repository CI](https://github.com/kburson/aitm/actions/runs/46711916386) · [Core CI](https://github.com/kburson/aitm/actions/runs/46711916696)

#627 remains in Dev and #628 remains draft. This batch proves the C20 reduction. The remaining suite-wide adapter budget and exact trunk push CI continue to gate eventual closure.

## Evidence

- [Per-node timings and counts](../attachments/2026-12-01-c20-qualification/c20-node-timings.csv) and [matched samples and coverage totals](../attachments/2026-12-01-c20-qualification/c20-local-evidence.json)
- [Sanitized legacy argv](../attachments/2026-12-01-c20-qualification/c20-before-git-argv.jsonl.gz) and [per-file coverage](../attachments/2026-12-01-c20-qualification/c20-coverage-by-file.json.gz)
- [Exact hosted evidence](../attachments/2026-12-01-c20-qualification/c20-hosted.json), [independent source review](../attachments/2026-12-01-c20-qualification/c20-source-review.json), and [trusted verifier](../attachments/2026-12-01-c20-qualification/c20-verifier.json)
- [Full local Core run commands and receipts](../attachments/2026-12-01-c20-qualification/c20-full-core-runs.json), [initial review disposition](../attachments/2026-12-01-c20-qualification/c20-source-review-initial.json), and [timing record](../attachments/2026-12-01-c20-qualification/c20-engagement.json)
