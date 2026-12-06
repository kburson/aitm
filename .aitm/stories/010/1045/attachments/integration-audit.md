# AITM integration inventory

Baseline is `trunk` at `7edfa1c103daff45a568c8cbceed817df5e5fa8c`, source tree `a36d7a14e4a6cc1ae42e44400abc00ba4c8f53c4`.

| Source | Unique cases | Integration cases |
| --- | ---: | ---: |
| Usage, board, dashboard, CI tooling and native sweep catalog across Linux and Darwin | 3,557 | 418 |
| Two uncatalogued coverage-site unit cases in actual collection | 2 | 0 |
| Core exact-tree hosted test plan | 1,979 | 29 |
| Core developer tooling read against the external contract rule | 56 | 13 |
| Standalone linter contracts and Windows NTFS | 4 | 4 |
| Native observer calibration pytest cases | 4 | 4 |
| **Full unique pytest inventory** | **5,602** | **468** |

This is 8.35%. The fixed-size suite can contain at most 448 integration tests under the 8% cap. Twenty one-for-one conversions reduce the integration count to 448 and bring the share to 7.997%. The catalog and Core lanes explicitly declare 447 integration cases. The eight separately collected linter, NTFS and observer cases are external integration by inspection. The 13 Core developer-tooling cases below are independent audit classifications. Leaving all 56 Core tooling cases out of the numerator gives 455 / 5,602 or 8.12%, which still crosses the cap.

Count each canonical pytest node ID once, including separately collected parametrized cases, rather than counting reruns, shards, subtests, platform repetitions, temporary pytest fixture children, lint, or non-pytest workflow smoke commands. Core `packaging`, `performance` and `platform` are empty of test cases. Their concrete Core installed-wheel and native contracts live in `tests/integration`. Native observer calibration fixture files are explicitly collected by the corresponding workflow and are distinct cases.

Linux’s sweep catalog contains 418 integration of 3,555 pytest nodes. Darwin's catalog contains 409 of 3,544. The Darwin collect-only profiles independently matched every Darwin catalog ID and found two additional coverage-site cases, `test_directory_totals_include_each_measured_descendant_once` and `test_distinct_sort_metadata_and_visible_coverage_bands`. These use the same synthetic fixture and in-process entry point as the cataloged coverage-site fast-unit cases, so the audit counts both as fast-unit. This produces 409 / 3,546 (11.53%) on the actual Darwin profile collection. The tests have no OS condition, giving a projected catalog-plus-source Linux profile of 418 / 3,557 (11.75%). No full-suite Windows runner is declared. The Windows-specific qualification cases are counted once in the union.

The [Core CI plan](https://github.com/kburson/aitm/actions/runs/47611963054/attempts/1) bears the exact landed tree ID even though GitHub's synthetic merge commit differs from the landed commit. Its one unit lane contains 1,950 nodes and its `git-1`–`git-4` and `linux-containment` lanes contain 29. The package has a separate published unit-floor check. That package floor and the sweep host columns are narrower than this full audit.

## Additional integration cases outside the sweep catalog

Retain the eight standalone boundary witnesses. The installed markdownlint and yamllint command cases qualify the real executable and argument contracts. The two Windows NTFS tests qualify custody and installed-report output. The Linux, Darwin and Windows observer calibrations qualify actual OS process observations and containment. Repeat platform runs of existing console/effort and Git transport witnesses do not add suite cases.

The thirteen Core developer-tooling cases explicitly exercise real boundaries.

- `test_binding_recovery_export.py::test_recovery_export_honors_existing_parents_modes_and_destination_type`
- `test_delivery_git_observations.py::test_selected_delivery_reads_exact_file_remote_and_clone_common_path`
- `test_setup_git_observations.py::test_selected_setup_reads_native_hooks_path_and_raw_head`
- Both cases in `test_setup_state_filesystem.py` and the case in `test_verification_run_filesystem.py`
- `test_pytest_guards.py::test_unit_guards_and_qualified_test_imports`, which spawns pytest to prove the harness guard
- `test_core_shards.py::test_core_lane_directory_creates_parents_and_preserves_existing_evidence`
- `test_linux_git_observer.py::test_selected_hardlink_and_independently_pinned_helper_count_as_git`
- The four cases of `test_linux_git_observer.py::test_changed_image_during_drain_cannot_yield_observed_receipt`

Retain a qualification witness for these real external effects. Move additional orchestration, normalized trace decisions, receipt warning/error branches and runtime-selection variants to isolated calls using fake process, trace, image identity, filesystem and receipt ports. The remaining 43 Core tooling nodes are counted as unit behavior in this audit because they exercise synthetic traces, injected failures or deterministic model behavior with incidental file fixtures. The scope to isolate their fixture I/O remains visible in the tests. Keep the real assertions in the 29 Core integration cases for packaged extension entry points, Git object and worktree behavior, reference transactions and leases, hook execution, descendant process cleanup, native confinement, filesystem publication and locks, SQLite WAL behavior, and locked offline tool execution. The [per-test decisions](integration-dispositions.tsv) identify where to extract duplicated decisions while retaining the real assertion.

## Which tests to change

The [per-test audit](integration-dispositions.tsv) covers all 468 currently counted integration cases. It identifies 230 candidates for isolated unit tests, 48 mixed cases whose internal decisions should be split from an external assertion, and 190 cases to retain at the boundary. The dispositions are proposals against the pinned source. A test counts as converted after its replacement runs in isolation and the catalog or suite inventory reflects the actual new boundary.

| First conversion group | Cases | Dependency to inject |
| --- | ---: | --- |
| `tools/ci/tests/test_tia_selection.py` | 52 | Prepared snapshots, inventories, dependency declarations, and policy ports |
| `tools/ci/tests/test_tia_controls.py` | 15 | Control inputs, snapshots, and admission results |
| `tools/ci/tests/test_ci_recovery.py` | 12 | Incident store, clock, and authenticated evidence reader |
| `tools/story_dashboard/tests/test_usage.py` | 8 | Pinned report and receipt evidence as in-memory inputs |
| `tools/story_dashboard/tests/test_render.py` | 4 | Snapshot and template inputs for render validation and output behavior |

Start with 20 cases in the selection-policy group for the current cap. Keep one real witness for each native contract, including Git object and lease behavior, process and containment behavior, SQLite durability, filesystem and watch semantics, IPC, installed CLI and wheel behavior, and authenticated provider or attestation paths. Retain credentialed and platform-specific proofs where their existing workflow authorizes them. Use recorded fixture payloads and fake clients for verification policy, parsing, and error branches that can be exercised without the external call. The sweep's two uncatalogued coverage-site tests are inventory drift and already count as units in this audit.
