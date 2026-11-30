# AITM #627 test optimization measurements

November 30, 2026 · [Story #627](https://github.com/kburson/aitm/issues/627) · [Draft PR #628](https://github.com/kburson/aitm/pull/628)

## Coverage and timing method

The full local product and tooling sequence ran on macOS 26.6.2 with git version 2.42.1 and Python 3.13.9. Source identity, tree and parents were `bdff5ec48607281b596d49d64089aeef9dc57119 a967137cf95a6ec37f003de110d10bf05a24fc7d a506d168498595d62bb7cc8ca36ad869e87065cd`. The final local planner and Core tooling checks used `960fd3bb7e94db31aa9b34031e31a678f96f00b7 fadd80417cbbfab0722c941ac96e85173f131022 2049b0b02a17d5886996e655a68711d1560ca472`. Six Core lanes could run concurrently. Usage, repository tooling and native checks ran as separate local jobs. There was no outer execution deadline.

The complete CSV has one row per measured node and run, including setup, call and teardown phases. A skipped case may have no call phase. Local elapsed times include concurrent process load and should be read separately from hosted Linux calibration.

The first full local sequence recorded 1 failed, 4,071 passed, 2 skipped. Native collection initially used the repository root and could not import its sibling Usage fixture. The corrected command ran from the package directory and passed all 39 native and watch cases. The unchanged Usage native watch test observed a change notification for a different root first. It passed on an isolated retry. The full Usage rerun recorded 1,779 passed, 1 skipped. All timed observations from the primary sequence, serial Usage retry, targeted watch retry and final tooling checks stay in the CSV. Concurrent diagnostic Usage runs had additional failures on the optimization branch and on the unchanged baseline. Those overlapping diagnostics are excluded from the timing comparison. The final Core tooling rerun recorded 8 passed. Core collected 1,323 unit tests and 114 integration tests, 1,437 total. Usage local collection had 1,642 unit tests and 138 integration tests, 1,780 total.

## Local job elapsed time

Full sequence took 1075.567 seconds of wall time. Final Core tooling took 0.452 seconds of wall time after collecting and checking the exact final planner input.

| Run | Lane | Wall s | Exit |
| --- | --- | --- | --- |
| Full | core-git-1 | 633.592 | 0 |
| Full | core-git-2 | 596.081 | 0 |
| Full | core-git-3 | 609.950 | 0 |
| Full | core-git-4 | 463.144 | 0 |
| Full | core-git-5 | 566.106 | 0 |
| Full | core-unit | 3.248 | 0 |
| Full | usage-product | 140.952 | 1 |
| Full | core-tooling | 0.955 | 0 |
| Full | repository-tooling | 299.835 | 0 |
| Full | macos-native | 0.228 | 2 |
| Full Usage retry | usage-product | 132.352 | 0 |
| Corrected native (JUnit) | macos-native | 1.463 | 0 |
| Final tooling | core-tooling | 0.440 | 0 |

## C19 real Git workload

The isolated, matching Trace2 method counted 7,882 top-level Git processes before and 5,703 after, a reduction of 27.6%. Child Git processes were excluded by session-ID depth. Both samples contained real expected-old `update-ref` calls and explicit leased pushes. The complete isolated pytest file took 93.13 seconds before and 60.73 seconds after.

| Exact test name | Before total s | After total s |
| --- | --- | --- |
| test_draft_identity | 31.952 | 11.549 |
| test_draft_tombstone_collision_retains_both_discards | 28.593 | 19.420 |
| test_lost_discard_cas_retains_request_and_publishes_retry | 11.425 | 10.113 |
| test_discard_publication_after_competing_push[disjoint] | 11.416 | 10.309 |
| test_discard_publication_after_competing_push[attachment] | 8.721 | 8.217 |

The ordinary case starts from an existing draft and attachment. It checks atomic removal and an idempotent replay from a second clone. The collision fixture seeds the winning tombstone, then lets AITM encounter the real lease and publish its retry. The real local CAS and both remote-advance contracts remain covered. Mocked replies cover command construction, environment isolation, Git errors, stale CAS, the exact push lease, and Python draft and idea rules.

## Hosted Linux shard choice

The original layout’s slowest pilot test step took 88 seconds. The first rebalanced run reached 128 seconds on its slowest test step. Its observed timings became the second calibration sample. Replaying the revised assignment against the first sample gives an 82.9-second maximum test-time sum. The exact calibration tree was `b4d5c44864c12e345d3399f4f7ec2db97ebd0180`. Its Linux node timings are historical weights for the final tree `fadd80417cbbfab0722c941ac96e85173f131022`. The final draft workflow reran every assigned node and reconciled the complete collection. The local planner verified that those assignments cover the same 1,437 measured product nodes exactly once. The expected values are sums of calibration JUnit times. The observed job step includes collection and validation work.

| Integration lanes | Estimated lane seconds | Slowest estimate s |
| --- | --- | --- |
| 4 | 102.192, 102.186, 102.184, 102.184 | 102.192 |
| 5 | 81.758, 81.739, 81.762, 81.744, 81.743 | 81.762 |

| Final hosted lane | Nodes | Observed JUnit total s | Hosted test-step wall s |
| --- | --- | --- | --- |
| git-1 | 22 | 57.307 | 61 |
| git-2 | 23 | 89.672 | 93 |
| git-3 | 23 | 116.034 | 120 |
| git-4 | 24 | 83.344 | 87 |
| git-5 | 22 | 103.278 | 106 |
| unit | 1323 | 1.655 | 6 |

[Initial Core CI](https://github.com/kburson/aitm/actions/runs/46452805017) · [Calibration Core CI](https://github.com/kburson/aitm/actions/runs/46453976841) · [Final Core CI](https://github.com/kburson/aitm/actions/runs/46454787453)

## Local timing projected onto the final assignment

These are sums of the observed local test times by final lane. They are a replay of the local timings, with the final placement verified separately. The sum of durations differs from a job's elapsed time.

| Final lane | Local test-time sum s |
| --- | --- |
| git-1 | 470.548 |
| git-2 | 691.022 |
| git-3 | 583.270 |
| git-4 | 508.184 |
| git-5 | 611.239 |
| unit | 1.771 |

## Every observed test over five seconds

65 distinct pytest nodes crossed the threshold in the local measurements below. A repeated node identifies a separate measured attempt.

| Exact pytest node | Run | Lane | Setup s | Call s | Teardown s | Total s | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `packages/aitm-core/tests/integration/test_c32.py::test_admit_stop_orders` | full-local-clean | core-git-2 | 0.542 | 224.642 | 0.000 | 225.184 | passed |
| `packages/aitm-core/tests/integration/test_c595.py::test_lost_reply_reconciles_exact_issue_on_closed_origin` | full-local-clean | core-git-1 | 0.550 | 213.673 | 0.001 | 214.224 | passed |
| `packages/aitm-core/tests/integration/test_c38.py::test_effective_review_is_published_with_clock_and_stop_precedence` | full-local-clean | core-git-3 | 0.532 | 189.017 | 0.243 | 189.792 | passed |
| `packages/aitm-core/tests/integration/test_c95.py::test_managed_selection_uses_exact_capture_without_successful_fallback_laundering` | full-local-clean | core-git-4 | 0.608 | 168.022 | 0.422 | 169.052 | passed |
| `packages/aitm-core/tests/integration/test_c22.py::test_graduate_links` | full-local-clean | core-git-5 | 0.475 | 157.011 | 0.000 | 157.486 | passed |
| `packages/aitm-core/tests/integration/test_c20.py::test_identity_once` | full-local-clean | core-git-4 | 0.581 | 139.888 | 0.000 | 140.469 | passed |
| `packages/aitm-core/tests/integration/test_c21.py::test_allocator_two_clones` | full-local-clean | core-git-3 | 0.527 | 121.983 | 0.000 | 122.510 | passed |
| `packages/aitm-core/tests/integration/test_c35.py::test_captured_run` | full-local-clean | core-git-5 | 0.559 | 121.842 | 0.000 | 122.401 | passed |
| `packages/aitm-core/tests/integration/test_c41.py::test_git_managed_delivery_recovers_single_effect_and_fences_interference` | full-local-clean | core-git-2 | 0.001 | 107.490 | 0.000 | 107.492 | passed |
| `packages/aitm-core/tests/integration/test_c595.py::test_stop_before_claim_cannot_send_or_publish_claim` | full-local-clean | core-git-1 | 1.173 | 104.020 | 0.000 | 105.193 | passed |
| `packages/aitm-core/tests/integration/test_c26.py::test_exact_content` | full-local-clean | core-git-2 | 0.502 | 103.840 | 0.000 | 104.342 | passed |
| `packages/aitm-core/tests/integration/test_c17.py::test_sync_and_reconcile` | full-local-clean | core-git-3 | 0.617 | 76.203 | 0.000 | 76.820 | passed |
| `packages/aitm-core/tests/integration/test_c30.py::test_expansion_gap_and_production_finalizer_registration` | full-local-clean | core-git-5 | 0.470 | 75.091 | 0.000 | 75.561 | passed |
| `packages/aitm-core/tests/integration/test_c36.py::test_macos_containment` | full-local-clean | core-git-1 | 0.545 | 71.560 | 0.259 | 72.364 | passed |
| `packages/aitm-core/tests/integration/test_c74.py::test_entity_authoring` | full-local-clean | core-git-3 | 0.501 | 70.267 | 0.000 | 70.768 | passed |
| `packages/aitm-core/tests/integration/test_c30.py::test_external_expansion_keeps_pause_through_lost_issuance_response` | full-local-clean | core-git-5 | 0.514 | 69.286 | 0.000 | 69.800 | passed |
| `packages/aitm-core/tests/integration/test_c29.py::test_installed_epic_uses_accepted_scope_and_explicit_nondelivery` | full-local-clean | core-git-3 | 0.499 | 51.222 | 0.000 | 51.722 | passed |
| `packages/aitm-core/tests/integration/test_c28.py::test_installed_transition_fences_started_attempts_and_keeps_authored_sync_on_refusal` | full-local-clean | core-git-2 | 0.540 | 49.965 | 0.000 | 50.505 | passed |
| `packages/aitm-core/tests/integration/test_c34.py::test_provision_policy` | full-local-clean | core-git-4 | 0.494 | 44.063 | 0.000 | 44.558 | passed |
| `packages/aitm-core/tests/integration/test_c608.py::test_installed_recovery_replays_every_implementer` | full-local-clean | core-git-2 | 0.507 | 41.200 | 0.000 | 41.707 | passed |
| `packages/aitm-core/tests/integration/test_c25.py::test_live_backfill_same_fact` | full-local-clean | core-git-5 | 0.488 | 34.454 | 0.000 | 34.942 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_racing_clones_replay_only_whole_disjoint_operations[authored]` | full-local-clean | core-git-1 | 0.560 | 31.748 | 0.000 | 32.308 | passed |
| `packages/aitm-core/tests/integration/test_c11.py::test_hosted_bootstrap_waits_for_landed_policy_and_retained_publication` | full-local-clean | core-git-1 | 0.059 | 30.853 | 0.000 | 30.912 | passed |
| `packages/aitm-core/tests/integration/test_c31.py::test_trip_precedence` | full-local-clean | core-git-5 | 0.483 | 30.228 | 0.000 | 30.711 | passed |
| `packages/aitm-core/tests/integration/test_c42.py::test_signoff_is_atomic_and_cold_restart_replays_the_exact_result` | full-local-clean | core-git-3 | 0.001 | 26.914 | 0.000 | 26.915 | passed |
| `packages/aitm-usage/tests/test_install.py::test_owned_launchagent_and_recoverable_upgrade` | full-local-clean | usage-product | 0.017 | 26.881 | 0.000 | 26.898 | passed |
| `packages/aitm-usage/tests/test_install.py::test_owned_launchagent_and_recoverable_upgrade` | usage-serial-rerun | usage-product | 0.015 | 26.118 | 0.000 | 26.133 | passed |
| `packages/aitm-core/tests/integration/test_c16.py::test_binding_generation` | full-local-clean | core-git-2 | 0.110 | 25.922 | 0.000 | 26.033 | passed |
| `packages/aitm-core/tests/integration/test_c21.py::test_local_only_graduation_is_one_planning_commit` | full-local-clean | core-git-3 | 0.058 | 24.190 | 0.000 | 24.248 | passed |
| `tools/ci/tests/test_tia_working_tree_report.py::test_exact_cli_on_production_anchor` | full-local-clean | repository-tooling | 0.001 | 24.088 | 0.000 | 24.089 | passed |
| `packages/aitm-core/tests/integration/test_c10.py::test_maximal_prefix_is_independently_recomputed` | full-local-clean | core-git-2 | 0.530 | 23.329 | 0.000 | 23.860 | passed |
| `packages/aitm-core/tests/integration/test_c33.py::test_capture_manifest` | full-local-clean | core-git-5 | 0.557 | 22.637 | 0.000 | 23.194 | passed |
| `packages/aitm-core/tests/integration/test_c19.py::test_draft_tombstone_collision_retains_both_discards` | full-local-clean | core-git-4 | 0.527 | 22.254 | 0.000 | 22.781 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_racing_clones_replay_only_whole_disjoint_operations[related]` | full-local-clean | core-git-1 | 0.519 | 20.955 | 0.000 | 21.475 | passed |
| `packages/aitm-core/tests/integration/test_c30.py::test_installed_local_expansion_fences_proposed_child_on_no_issuance` | full-local-clean | core-git-5 | 0.057 | 21.050 | 0.000 | 21.107 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_racing_clones_replay_only_whole_disjoint_operations[policy]` | full-local-clean | core-git-1 | 0.523 | 20.343 | 0.000 | 20.866 | passed |
| `packages/aitm-core/tests/integration/test_c43.py::test_installed_sync_replays_a_published_action_after_restart` | full-local-clean | core-git-5 | 0.523 | 20.154 | 0.000 | 20.677 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_racing_clones_replay_only_whole_disjoint_operations[disjoint]` | full-local-clean | core-git-1 | 0.522 | 18.643 | 0.000 | 19.165 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_installed_describe_observes_a_lost_ack[False]` | full-local-clean | core-git-1 | 0.529 | 16.199 | 0.000 | 16.728 | passed |
| `packages/aitm-core/tests/integration/test_c18.py::test_installed_queries_pin_freshness_without_transport` | full-local-clean | core-git-3 | 0.579 | 14.481 | 0.000 | 15.060 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_installed_describe_observes_a_lost_ack[True]` | full-local-clean | core-git-1 | 0.576 | 13.578 | 0.000 | 14.155 | passed |
| `packages/aitm-core/tests/integration/test_c63.py::test_installed_extension_composes_only_under_committed_policy` | full-local-clean | core-git-3 | 0.058 | 13.933 | 0.000 | 13.991 | passed |
| `packages/aitm-core/tests/integration/test_c71.py::test_installed_split_publishes_scope_and_invalidations_in_one_commit` | full-local-clean | core-git-4 | 0.486 | 12.532 | 0.000 | 13.018 | passed |
| `packages/aitm-core/tests/integration/test_c11.py::test_reconfigure_continuity_preserves_history_and_refuses_a_forged_anchor` | full-local-clean | core-git-1 | 0.067 | 12.632 | 0.000 | 12.700 | passed |
| `packages/aitm-usage/tests/test_install.py::test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues` | full-local-clean | usage-product | 0.016 | 12.624 | 0.000 | 12.640 | passed |
| `packages/aitm-core/tests/integration/test_c12.py::test_hook_chain` | full-local-clean | core-git-4 | 0.066 | 12.499 | 0.000 | 12.565 | passed |
| `packages/aitm-core/tests/integration/test_c62.py::test_review_requires_the_accepted_resolution_on_the_installed_route` | full-local-clean | core-git-2 | 0.001 | 12.352 | 0.000 | 12.352 | passed |
| `packages/aitm-usage/tests/test_install.py::test_installed_scope_launcher_upgrade_preserves_old_receipt_and_queues` | usage-serial-rerun | usage-product | 0.017 | 12.326 | 0.000 | 12.343 | passed |
| `packages/aitm-core/tests/integration/test_c19.py::test_draft_identity` | full-local-clean | core-git-4 | 0.506 | 11.719 | 0.000 | 12.225 | passed |
| `packages/aitm-core/tests/integration/test_c08.py::test_published_invalid_descendant_is_retained_as_checkpoint_without_moving_writer` | full-local-clean | core-git-1 | 0.539 | 11.297 | 0.000 | 11.836 | passed |
| `packages/aitm-core/tests/integration/test_c19.py::test_lost_discard_cas_retains_request_and_publishes_retry` | full-local-clean | core-git-4 | 0.577 | 11.208 | 0.000 | 11.785 | passed |
| `packages/aitm-core/tests/integration/test_c39.py::test_ordinary_git_delivery_refuses_wrong_target_updates` | full-local-clean | core-git-3 | 0.001 | 10.747 | 0.000 | 10.747 | passed |
| `packages/aitm-core/tests/integration/test_c19.py::test_discard_publication_after_competing_push[disjoint]` | full-local-clean | core-git-4 | 0.474 | 9.930 | 0.000 | 10.404 | passed |
| `tools/ci/tests/test_tia_working_tree_report.py::test_exact_cli_qualifies_post_supervisor_anchor` | full-local-clean | repository-tooling | 0.001 | 10.115 | 0.000 | 10.116 | passed |
| `tools/ci/tests/test_tia_local.py::test_selection_failure_runs_entire_applicable_suite` | full-local-clean | repository-tooling | 0.163 | 9.367 | 0.000 | 9.530 | passed |
| `packages/aitm-core/tests/integration/test_c08.py::test_refresh_recovers_durable_journal_and_real_ref_transition[False]` | full-local-clean | core-git-1 | 0.509 | 8.388 | 0.000 | 8.897 | passed |
| `packages/aitm-core/tests/integration/test_c19.py::test_discard_publication_after_competing_push[attachment]` | full-local-clean | core-git-4 | 0.515 | 8.115 | 0.000 | 8.630 | passed |
| `packages/aitm-core/tests/integration/test_c09.py::test_describe_attempts_default_publication` | full-local-clean | core-git-1 | 0.500 | 8.039 | 0.000 | 8.538 | passed |
| `tools/ci/tests/test_tia_local.py::test_selected_run_reports_real_failure_and_plan_identity` | full-local-clean | repository-tooling | 0.222 | 7.273 | 0.000 | 7.495 | passed |
| `tools/ci/tests/test_tia_local.py::test_missing_child_is_not_a_local_pass` | full-local-clean | repository-tooling | 0.170 | 7.072 | 0.000 | 7.242 | passed |
| `packages/aitm-usage/tests/test_install.py::test_portable_supervisor_reaps_owned_service_across_controllers` | full-local-clean | usage-product | 0.017 | 6.981 | 0.000 | 6.998 | passed |
| `packages/aitm-usage/tests/test_install.py::test_portable_supervisor_reaps_owned_service_across_controllers` | usage-serial-rerun | usage-product | 0.016 | 6.572 | 0.000 | 6.589 | passed |
| `packages/aitm-core/tests/integration/test_c08.py::test_refresh_discards_in_flight_candidate_after_other_refresh_admits_new_frontier` | full-local-clean | core-git-1 | 0.493 | 5.912 | 0.000 | 6.405 | passed |
| `packages/aitm-core/tests/integration/test_c18.py::test_index_snapshot_is_atomic_with_exact_fallback` | full-local-clean | core-git-3 | 0.556 | 5.691 | 0.000 | 6.247 | passed |
| `packages/aitm-core/tests/integration/test_c08.py::test_refresh_recovers_durable_journal_and_real_ref_transition[True]` | full-local-clean | core-git-1 | 0.497 | 5.552 | 0.000 | 6.049 | passed |
| `packages/aitm-core/tests/integration/test_c11.py::test_init_resume_preserves_one_genesis_without_committing_policy` | full-local-clean | core-git-1 | 0.057 | 5.918 | 0.000 | 5.976 | passed |
| `packages/aitm-usage/tests/test_service_process.py::test_real_service_crash_enrollment_and_private_state` | full-local-clean | usage-product | 0.000 | 5.367 | 0.001 | 5.368 | passed |
| `packages/aitm-core/tests/integration/test_c08.py::test_refreshes_anchored_code_and_planning_from_separate_exact_refs` | full-local-clean | core-git-1 | 0.466 | 4.722 | 0.000 | 5.188 | passed |
