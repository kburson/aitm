# C21 zero-Git workflow qualification

Draft #628 head `84b00f96015e70962ff1aea02c956e8808034cf5` at base `a506d168498595d62bb7cc8ca36ad869e87065cd` tested as merge `700f864f6de4aed82ff1f43c4eb5a85d176c0b8e` and tree `ccac5da491879784104397ef804e7a179c7ebbcd`. Both legacy installed workflows were replaced by five guarded in-memory workflow tests and six stubbed adapter cases. The replacements use the production allocator, validation, candidate finalization, publication, local bootstrap and graduation CLI. They preserve the lost lease, winning number, blocked preflight, lost acknowledgement, one-commit local graduation and recovery assertions. The C21 delta changes only Core tests and their fixture support. [Exact accepted plan](../plan/2026-12-01-c21-adapter-only.md)

## Same-machine measurement

The old C21 file ran at the qualified C20 draft head `51455258318ea76d07be046ca6b6495061a8f764`. The three replacement workflow samples ran on the same macOS arm64 host with Python 3.13.9, pytest 9.2.0, Coverage.py 7.17.2, uv 0.10.6 and PATH Git 2.42.1. The matched harness used a credential-free home, a GitHub refusal stub, serial pytest, Trace2, Python process audit and branch/subprocess coverage. Planning and environment setup took place during the before run. The matched samples did not overlap another test suite. The after run enables the repository unit process/network guard. Both samples disabled fixture virtualenv instrumentation. The observed host load is recorded in the JSON. These timings include observation overhead and reflect different workflow fixture work. The full Core run uses concurrent product lanes.

| Sample | Nodes | Setup sum (s) | Call sum (s) | Teardown sum (s) | Total phase sum (s) | Pytest wall (s) | Harness wall (s) | Direct Git | Descendant Git |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy C21 | 2 | 1.200630 | 263.090757 | 0.000598 | 264.291985 | 264.660000 | 265.084869 | 13,618 | 440 |
| Replacement workflow 1 | 5 | 0.066956 | 0.356758 | 0.000731 | 0.424445 | 0.760000 | 1.433668 | 0 | 0 |
| Replacement workflow 2 | 5 | 0.067716 | 0.373220 | 0.000845 | 0.441781 | 0.720000 | 1.035976 | 0 | 0 |
| Replacement workflow 3 | 5 | 0.063384 | 0.349145 | 0.000754 | 0.413282 | 0.690000 | 1.002607 | 0 | 0 |
| Stubbed adapter | 6 | 0.004989 | 0.003660 | 0.000688 | 0.009337 | 0.260000 | 0.553733 | 0 | 0 |

The legacy cases used 13,618 top-level and 440 descendant Git starts. The Python audit also recorded nine installed AITM CLI launches. All replacement workflow and adapter samples recorded zero Trace2 starts and zero audited launch attempts across collection, setup, call, teardown, and observed descendants. The payload maintains exact sanitized legacy fixture argv. Trace2 did not record stdin and can miss execs with both instrumentation channels removed. The unit guard blocks external creation through the Python process/network boundaries. The isolated measured samples allowed no real issue or PR creation.

## Coverage

| Actual selection | Lines | Branches |
| --- | ---: | ---: |
| LocalBacklog module, legacy C21 | 153 / 183 (83.61%) | 36 / 62 (58.06%) |
| LocalBacklog module, workflows after | 153 / 183 (83.61%) | 38 / 62 (61.29%) |
| LocalBacklog module, workflows and adapter after | 156 / 183 (85.25%) | 41 / 62 (66.13%) |
| Graduation module, legacy C21 | 256 / 353 (72.52%) | 51 / 106 (48.11%) |
| Graduation module, workflows after | 256 / 353 (72.52%) | 51 / 106 (48.11%) |
| Graduation module, workflows and adapter after | 256 / 353 (72.52%) | 51 / 106 (48.11%) |
| All Core files, legacy C21 only | 5,680 / 18,178 (31.25%) | 839 / 5,888 (14.25%) |
| All Core files, replacement C21 workflows and adapter | 5,143 / 18,178 (28.29%) | 662 / 5,888 (11.24%) |
| Previous C20 combined local Core | 16,388 / 18,178 (90.15%) | 4,490 / 5,888 (76.26%) |
| Updated C21 combined local Core | 16,386 / 18,178 (90.14%) | 4,492 / 5,888 (76.29%) |
| Updated C21 local Core unit | 12,284 / 18,178 (67.58%) | 3,080 / 5,888 (52.31%) |
| Updated C21 local Core integration | 14,110 / 18,178 (77.62%) | 3,270 / 5,888 (55.54%) |
| Historical local Usage baseline | 18,687 / 20,685 (90.34%) | 5,533 / 7,100 (77.93%) |
| Updated hosted Linux Usage | 18,749 / 20,685 (90.64%) | 5,587 / 7,100 (78.69%) |

The matched coverage selections use the same denominators. The former C21 workflow exercised transport, installation fixture and Git plumbing. The new workflow keeps the actual local bootstrap and production allocator paths and injects shared ref observations. This changes incidental package coverage. File-level results and the combined focal module's gained and lost positions are available for inspection. Updated full local Core recorded 1,505 passing product cases and one platform skip for the Linux namespace test. Eight Core tooling cases passed separately. C34 and C35 ran with sandboxed localhost wheel input and C36 ran with its own sandbox, as in the C20 measurement. The candidate did not repeat local Usage, and fresh hosted Usage remains a separate Linux measurement.

Combined Core gained three lines and five branches in `providers/local.py` and lost five lines and three branches in `store/fetch.py` (the missing shared observation path). The replacement offline scenario injects a typed stale frontier and still asserts the allocator's refusal, unchanged tips and absent lease. Net combined coverage changed by two fewer lines and two more branches. The focused `graduation.py` coverage stayed the same.

## Exact qualification

Repository CI `46725519628` and Core CI `46725519545` passed with the same tested merge. Core collected 1,406 unit and 100 integration cases (6.64% integration). Usage collected 1,644 unit and 142 integration cases (7.95% integration). The five existing Core integration shards were retained. Independent Grok 4.7 accepted the plan on recovery. The first response's PASS echoed an incomplete digest. The independent draft source review and trusted exact-base verifier passed for this candidate. [Repository CI](https://github.com/kburson/aitm/actions/runs/46725519628) · [Core CI](https://github.com/kburson/aitm/actions/runs/46725519545)

#627 remains in Dev and #628 remains draft pending the suite-wide adapter budget and eventual trunk qualification.

## Evidence

- [Per-node timings and launch counts](../attachments/2026-12-01-c21-qualification/c21-node-timings.csv), [matching measurements, coverage and UTC](../attachments/2026-12-01-c21-qualification/c21-local-evidence.json), and [sanitized legacy Git argv](../attachments/2026-12-01-c21-qualification/c21-before-git-argv.jsonl.gz)
- [Full local Core execution](../attachments/2026-12-01-c21-qualification/c21-full-core-runs.json) and [per-file coverage](../attachments/2026-12-01-c21-qualification/c21-coverage-by-file.json.gz)
- [Exact plan review](../attachments/2026-12-01-c21-qualification/c21-plan-review.json), [hosted receipts](../attachments/2026-12-01-c21-qualification/c21-hosted.json), [source review](../attachments/2026-12-01-c21-qualification/c21-source-review.json), and [trusted exact-base verifier](../attachments/2026-12-01-c21-qualification/c21-verifier.json)
- [Initial plan-review disposition](../attachments/2026-12-01-c21-qualification/c21-plan-review-initial.json) and [UTC engagement record](../attachments/2026-12-01-c21-qualification/c21-engagement.json)
