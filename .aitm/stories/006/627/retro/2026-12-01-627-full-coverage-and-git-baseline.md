# AITM #627 full local coverage and Git launch baseline

December 1, 2026. The detached Codex-managed measurement checkout matched draft #628 head `15ae867bfe41e2df6f5d348fe639e70d962e69bc` and tree `ccd6fd3b6136455fbedb4634d2415eb040956e80`. The live base was `a506d168498595d62bb7cc8ca36ad869e87065cd` and the synthetic merge was `25a11a2ed3022b8aceb05a2364ceb6a2665b677a` with the same tree. The macOS measurements executed the head. The authenticated Linux artifacts identify the synthetic merge. [Draft #628](https://github.com/kburson/aitm/pull/628) · [Repository CI](https://github.com/kburson/aitm/actions/runs/46679142213) · [Core CI](https://github.com/kburson/aitm/actions/runs/46679142292)

## Test execution

The first full sequence completed in 839.588 seconds. The corrected full sequence completed in 1,049.561 seconds. Their UTC intervals overlap. There was no outer execution deadline. Timings include coverage, tracing, sandbox startup and host contention. They establish a repeated execution and attribution record. Hosted Linux timing is used for shard projections.

The corrected full sequence recorded 54 failed, 4,100 passed, 2 skipped. With passing same-tree retries substituted for failed primary nodes, it recorded **4,154 passed, 2 skipped**. Collection and retries retain separate receipts. Native and product lanes share some Usage node IDs, and these are execution counts. Local unique product collections were Core 1,375 unit and 103 integration, and Usage 1,642 unit and 138 integration. Hosted Linux confirmed Core 1,375 plus 103 and Usage 1,644 plus 142. The product collection differences are listed in the reconciliation JSON. Actual Linux namespaces, Linux-only Usage filesystem variants, and Windows-specific runtime tests are platform exclusions. The portable effort wheel was also built and exercised on this Mac.

The Core product used Python 3.13.9 in the root locked `--no-editable` environment. Coverage.py 7.17.2 was added as an observation tool to that environment. Usage and repository tooling used the separate Usage lock. Both used pytest 9.2.0 and uv 0.10.6. The Mac was arm64 and macOS 26.6.2. PATH Git was 2.42.1. Tests invoking the platform Git used Apple Git 2.54.0 (Apple Git-157). The offline signature fixture used GitHub CLI 2.97.0 with a local Sigstore bundle and a custom trusted root. The separate local file lint used Node 24.20.0, the locked Markdown/YAML dependencies and the pinned actionlint 1.7.12. Setup ran before measurement.

| Corrected sample | Collection | Outcome | Wall seconds | Direct Git | Git descendants |
| --- | ---: | --- | ---: | ---: | ---: |
| core-collection | 1,478 | collection | 1.383 | 0 | 0 |
| usage-collection | 1,780 | collection | 1.207 | 0 | 0 |
| core-unit | 1,375 | 1,375 passed | 27.414 | 0 | 0 |
| core-git-1 | 19 | 19 passed | 884.379 | 29,825 | 1,283 |
| core-git-2 | 20 | 20 passed | 889.310 | 29,972 | 1,440 |
| core-git-3 | 23 | 23 passed | 701.698 | 18,807 | 584 |
| core-git-4 | 20 | 2 failed, 17 passed, 1 skipped | 677.801 | 18,189 | 961 |
| core-git-5 | 21 | 1 failed, 20 passed | 1,048.142 | 38,538 | 1,667 |
| usage-fast-unit | 1,642 | 1,642 passed | 356.079 | 0 | 0 |
| usage-local-integration | 85 | 85 passed | 131.037 | 0 | 0 |
| usage-systems-integration | 53 | 3 failed, 49 passed, 1 skipped | 99.813 | 1,969 | 332 |
| core-tooling | 8 | 8 passed | 1.063 | 0 | 0 |
| repository-tooling | 851 | 48 failed, 803 passed | 618.598 | 11,400 | 210 |
| macos-native | 39 | 39 passed | 1.839 | 0 | 0 |

Every slow execution is in the five-second CSV. The corrected primary run has **90 over five seconds** and **61 alerts over ten seconds**. The external-call CSV includes every attributed observation above ten launches or launch attempts under the stated observation rules. The corrected primary sample had **313** such observations. The full file carries each node’s setup, call, teardown, sum and wall interval, skip reason, phase-level Git counts and audit counts. A missing phase is empty. The attempt and node IDs identify repeats.

## Installed Git and external processes

The corrected primary run observed **155,177 Git starts**, comprising **148,700 top-level starts** and **6,477 Git descendants**. 0 starts remain unattributed and 487 were attributed by position within a serial phase. There were 0 invalid trace lines, 0 descendants whose top Trace2 session had no start record and 0 timing-versus-environment conflicts. Tagged attribution takes precedence when an asynchronously completing child’s timestamp crosses into the next node.

Count one Trace2 start per session ID. Assign a leading Trace2 session as direct and a nested session as a Git descendant. A top-level Git launch may originate inside an installed CLI, fixture or other non-Git child. Preserve Python process attempts independently, including failed launches. For the over-ten external-call list, count Trace2 Git starts and audited non-Git launch attempts, with an additional threshold check against Python attempts alone when they are the stronger evidence. This avoids adding the same audited Git invocation to its Trace2 start. Git’s own child-start notifications remain separately observable. Those already matched by child PID and ancestry to a Trace2 Git start contribute no additional Git start. Unmatched notifications can include shells, helpers or untraced Git. The record keeps them outside the strict total.

Per-lane Git Trace2 captured argv and inherited sequence and node tags. The corrected harness restored trace variables on Python Git launches when fixtures cleared Git’s environment and used a PATH shim to re-enable them before exec. Absolute Git invocations were observed when they inherited trace variables or passed through an audited Python boundary. Sanitized argv retains fixture paths, order, ref and option argument tokens. Host scratch and checkout prefixes are substituted. Normalize per-test scratch roots and full object identities for the independent argument-shape grouping. Neither the trace nor the argument inventory records cat-file batch stdin, object body stdin or pipe content. Those byte-level contracts belong in the proposed adapter tests.

Coverage and process evidence are bounded by available observation. Git binaries reached after both environment and PATH reset, opaque/native child processes, and Python interpreters without startup instrumentation can be missed. No administrator-level whole-system exec monitor was available. Counts are observed lower bounds where those gaps apply. There were 149,820 audited Python attempts with a Git executable name versus 148,700 top-level Trace2 starts. The net difference of 1,120 mixes unrealized or stubbed attempts and real launches outside one of the observers. It is visible per lane and is not added to the Trace2 count. CI checkout, package provisioning before the lane, authenticated read-only metadata/artifact retrieval, signed verification outside pytest, and local file/lint operations are outside the pytest budget. Known repeat lanes, including native overlap, effort-wheel, helper coverage, smoke and retries, have separate run receipts. They have no second contribution to the primary total.

## Coverage

Branch and parallel data collection used Coverage.py’s subprocess patch and source-scoped collection. The merge maps installed package copies back to their tracked source and combines raw execution data by line and branch rather than averaging percentages. Coverage for newly installed Core fixture CLIs uses an observation-only startup hook in eligible test-owned virtualenvs. The activation retries did not modify sealed product-owned runtime environments. Isolated environment-stripped, signed runtime or abruptly terminated child code may have unavailable coverage. Local percentages reflect the recorded Mac test outcomes and retries. Hosted figures retain the independent Linux platform and CI semantics.

| Coverage scope | Lines | Branches |
| --- | ---: | ---: |
| Core unit | 11,891 / 18,178 (65.41%) | 2,958 / 5,888 (50.24%) |
| Core integration including successful retries | 14,213 / 18,178 (78.19%) | 3,300 / 5,888 (56.05%) |
| Core product combined | 16,372 / 18,178 (90.06%) | 4,477 / 5,888 (76.04%) |
| Usage unit | 17,378 / 20,685 (84.01%) | 5,061 / 7,100 (71.28%) |
| Usage integration including successful runtime retry | 15,987 / 20,685 (77.29%) | 3,928 / 7,100 (55.32%) |
| Usage product combined | 18,687 / 20,685 (90.34%) | 5,533 / 7,100 (77.93%) |
| Usage product plus installed CLI smoke | 18,687 / 20,685 (90.34%) | 5,533 / 7,100 (77.93%) |
| Usage native suite only | 2,693 / 20,685 (13.02%) | 135 / 7,100 (1.90%) |
| Usage installed effort wheel only | 4,614 / 20,685 (22.31%) | 1,335 / 7,100 (18.80%) |
| Local CI policy helper scope | 1,067 / 1,161 (91.90%) | 356 / 412 (86.41%) |
| Hosted Linux exact helper policy scope | 1,082 / 1,161 (93.20%) | 360 / 412 (87.38%) |
| Hosted Linux exact Usage product | 18,749 / 20,685 (90.64%) | 5,587 / 7,100 (78.69%) |

## Recovery samples

The first harness lacked the nested tooling interpreter cache, denied local Unix sockets and used long paths. The corrected run provided the cached locked runtime, allowed local sockets and used short private paths. For C34 and C35, targeted retries allowed uv to use only the fixture wheel served on localhost through the network sandbox. An early coverage bootstrap attempted a write into an already sealed Core runtime. The final retry skipped that path. C36 used its own sandbox with a sanitized outer environment and the GitHub transport stub after a minimal canary reproduced the macOS failure to nest sandbox-exec. The C36 fixture uses file-only Git and localhost. The Usage installation and activation retries preserved the installed runtime exactly by disabling fixture virtualenv bootstrap. The repository verifier’s local signature cases used a read-only GitHub CLI allowlist restricted to the existing fixture bundles and trusted root, under the network sandbox. No test could create a GitHub issue or PR with the injected credential-free homes and stubbed transport.

The first complete sample’s largest passing test, C20, used 13,643 Git starts and the corrected pass reproduced that count. The completed C35 retry recorded 11,438, and the C21 allocator used 11,801. The C20 workflow is the next proposed migration. The plan targets zero and preserves five integration shards based on the exact Linux replay. #627 remains in Dev and #628 remains draft.

## Artifacts

- [Run commands, receipt times and outcome counts](../attachments/2026-12-01-627-full-baseline/sequence.json) and [first full sequence](../attachments/2026-12-01-627-full-baseline/initial-sequence.json) with [initial per-node timings](../attachments/2026-12-01-627-full-baseline/initial-node-timings-and-launches.csv.gz) and [initial sanitized argv](../attachments/2026-12-01-627-full-baseline/initial-git-argv-by-node.jsonl.gz)
- [Reconciled test and process counts](../attachments/2026-12-01-627-full-baseline/baseline-reconciliation.json)
- [Per-node phase timings and process counts](../attachments/2026-12-01-627-full-baseline/node-timings-and-launches.csv), [over five seconds](../attachments/2026-12-01-627-full-baseline/over-five-seconds.csv), and [over ten observed external calls](../attachments/2026-12-01-627-full-baseline/over-ten-external-calls.csv)
- [Sanitized Git argv by node](../attachments/2026-12-01-627-full-baseline/git-argv-by-node.jsonl.gz) and [normalized Git argv shapes](../attachments/2026-12-01-627-full-baseline/git-normalized-shapes.json)
- [Coverage totals](../attachments/2026-12-01-627-full-baseline/coverage-totals.json) and [per-file coverage](../attachments/2026-12-01-627-full-baseline/coverage-by-file.json.gz)
- [Core shard projection](../attachments/2026-12-01-627-full-baseline/shard-projection.json)
