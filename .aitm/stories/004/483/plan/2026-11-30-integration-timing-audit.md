# Integration tests that crossed 10 seconds

Flag each integration test whose setup, test call and teardown exceed 10 seconds. The warning is a review trigger. Keep the exact pre-merge suite and assess the flagged contract before changing coverage.

These are full hosted Ubuntu collections at the same product behavior across the three Core sharding pilots. The timing varies between runs. A test appears below if it crossed 10 seconds even once. Counts are for these Linux runs. macOS and Windows require their own measurements.

For a real Git or issue-management test, state the external behavior first. Use the shortest fixture needed to observe it. Exercise the happy response, material failures and boundary outcomes at that interface. Keep domain and lifecycle decision permutations at a unit seam. The long Core tests often use real local Git and injected issue-provider doubles. They do not establish a live GitHub GraphQL contract.

## Core

**17 of 106** unique integration tests crossed 10 seconds in the measured runs. Durations are in seconds, in run order. [46418129653](https://github.com/kburson/aitm/actions/runs/46418129653) · [46418783307](https://github.com/kburson/aitm/actions/runs/46418783307) · [46419500898](https://github.com/kburson/aitm/actions/runs/46419500898)

| Test | Runs | Boundary to review |
| --- | --- | --- |
| `test_c32.py::test_admit_stop_orders` | 36.80 / 24.00 / 41.59 | Authoritative ref ordering for admission and stop. Keep one explicit ref race. Exercise the scheduling state cases with in-memory ports. |
| `test_c595.py::test_lost_reply_reconciles_exact_issue_on_closed_origin` | 21.51 / 36.84 / 27.68 | Git custody against stop and lost reply. The issuer is a test double. Exercise issue-provider decisions separately from the authoritative ref change. |
| `test_c38.py::test_effective_review_is_published_with_clock_and_stop_precedence` | 36.19 / 21.38 / 25.75 | Real Git Review publication and competing planning CAS. Separate the exact ref change from review evidence and clock decisions. |
| `test_c95.py::test_managed_selection_uses_exact_capture_without_successful_fallback_laundering` | 34.64 / 20.95 / 28.43 | Real Git plus uv verifies capture-bound execution. Keep the subprocess boundary small and reuse unit tests for selection and fallback policy. |
| `test_c22.py::test_graduate_links` | 16.39 / 27.16 / 15.77 | Atomic relationship and graduation writes in one Git tree. Keep the atomic publish proof and move policy permutations to the unit boundary. |
| `test_c20.py::test_identity_once` | 24.96 / 14.17 / 20.42 | Real planning-ref custody. The issuer is a fake. Isolate the Git commit invariant and exercise issuer outcomes at the provider interface. |
| `test_c19.py::test_draft_identity` | 16.89 / 17.06 / 24.74 | Local expected-ref update, disjoint and overlapping remote updates, tombstone collision, and retained operation readback. The recovery candidate isolates each Git contract. |
| `test_c26.py::test_exact_content` | 23.01 / 14.34 / 22.98 | Atomic review import and accepted document bytes in real Git. Keep a minimal object/readback case and exercise document evidence permutations as unit tests. |
| `test_c35.py::test_captured_run` | 21.42 / 21.02 / 16.18 | Captured child execution with real Git and uv. Separate the executable and capture contract from policy evaluation. |
| `test_c21.py::test_allocator_two_clones` | 19.56 / 13.20 / 15.84 | Two-clone expected-ref contention and lost push acknowledgement. Extract each transport result with minimal setup and use unit tests for allocation decisions. |
| `test_c41.py::test_git_managed_delivery_recovers_single_effect_and_fences_interference` | 10.69 / 18.37 / 18.39 | Git delivery effects, recovery after acknowledgement loss, and refusal of a competing update. Retain representative actual ref effects. |
| `test_c595.py::test_stop_before_claim_cannot_send_or_publish_claim` | 10.31 / 17.88 / 13.10 | Git custody against stop and lost reply. The issuer is a test double. Exercise issue-provider decisions separately from the authoritative ref change. |
| `test_c74.py::test_entity_authoring` | 10.53 / 14.09 / 11.26 | Installed writes to local/shared planning. Isolate the Git bytes and expected ref movement. Exercise authoring input variants in unit tests. |
| `test_c30.py::test_expansion_gap_and_production_finalizer_registration` | 13.27 / 13.60 / 7.72 | Git CAS when reservation or publication changes. Cover the exact ref effect separately from expansion and issuer decisions. |
| `test_c17.py::test_sync_and_reconcile` | 13.44 / 10.19 / 11.62 | Scoped fetch, ref reconciliation and the shared push fence. Keep one comparison at the real Git adapter and exercise reconciliation decisions with pinned inputs. |
| `test_c30.py::test_external_expansion_keeps_pause_through_lost_issuance_response` | 12.40 / 12.33 / 7.08 | Git CAS when reservation or publication changes. Cover the exact ref effect separately from expansion and issuer decisions. |
| `test_c34.py::test_provision_policy` | 7.87 / 11.02 / 9.90 | Locked wheel provisioning and offline preparation. Audit as a packaging/runtime contract separate from Git and issue management. |

## Usage

**5 of 142** unique integration tests crossed 10 seconds in the measured runs. Durations are in seconds, in run order. [46418129730](https://github.com/kburson/aitm/actions/runs/46418129730) · [46418783203](https://github.com/kburson/aitm/actions/runs/46418783203) · [46419500880](https://github.com/kburson/aitm/actions/runs/46419500880)

| Test | Runs | Boundary to review |
| --- | --- | --- |
| `test_install.py::test_owned_launchagent_and_recoverable_upgrade` | 35.46 / 35.72 / 49.41 | Installed launcher, supervisor, and upgrade contracts at the OS boundary. Partition by process/install behavior and audit setup reuse. |
| `test_install.py::test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues` | 17.84 / 17.44 / 24.79 | Installed launcher, supervisor, and upgrade contracts at the OS boundary. Partition by process/install behavior and audit setup reuse. |
| `test_service_process.py::test_real_service_crash_enrollment_and_private_state` | 10.83 / 10.66 / 14.50 | Actual process exit and durable enrollment. Retain a focused process contract and shorten fixture startup. |
| `test_install.py::test_portable_supervisor_reaps_owned_service_across_controllers` | 9.06 / 9.92 / 12.83 | Installed launcher, supervisor, and upgrade contracts at the OS boundary. Partition by process/install behavior and audit setup reuse. |
| `test_monitor_journal.py::test_verified_claude_branches_record_one_durable_content_dispute[head-child]` | 7.19 / 6.12 / 12.51 | Durable journal recovery. Validate the storage commit boundary directly and exercise decision permutations in memory. |

For a future GitHub GraphQL adapter, test the request, pagination, returned error and lost-response behavior at the transport interface. A live verification needs a disposable issue context and should confirm only the behavior specific to GitHub. Core Git tests provide independent ref and object evidence.
