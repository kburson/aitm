# Platform routing changes since the C04 audit

Exact source `a073509eabd9f0c28ee2348daea302d6f3e45832`, tree `7b54b6890597cef0d2321c7d2bd37642e45b12ef`. The [original physical-host
inventory](../../694/plan/platform-ci-inventory.md) at `36194e35b24eb494455b5e4cd08528e736dc08d8`
counted 6 Linux-exclusive product cases, 16 macOS-exclusive, and
2 Windows-exclusive. Four additional calibration cases exercised native
measurement.

This source adds 5 Linux-only category selections since that
inventory. They exercise selected custody contracts with disposable local
fixtures. The portable policy tests keep their fake-backed assertions.

- `packages/aitm-usage/tests/test_effort_pinned_publication.py::test_native_report_fetch_reuses_private_ref_after_remote_rewind`
- `packages/aitm-usage/tests/test_host_fs_security.py::test_linux_private_tree_removal_checks_selected_inode_and_never_follows_links`
- `tools/story_dashboard/tests/test_evidence.py::test_prospective_filesystem_reads_bounded_bytes_and_refuses_unsafe_leaves`
- `tools/story_dashboard/tests/test_planning_checkout.py::test_dashboard_make_keeps_fetch_output_and_stops_before_snapshot_on_failure`
- `tools/story_dashboard/tests/test_planning_checkout.py::test_dashboard_planning_git_updates_tracking_ref_offline`

The Core developer-tooling directory adds 5 explicitly
Linux-gated fixture cases. The ordinary Core hosted product roster remains
governed by its exact collection and containment checks.

- `packages/aitm-core/tests_tooling/test_binding_recovery_export.py::test_recovery_export_honors_existing_parents_modes_and_destination_type`
- `packages/aitm-core/tests_tooling/test_delivery_git_observations.py::test_selected_delivery_reads_exact_file_remote_and_clone_common_path`
- `packages/aitm-core/tests_tooling/test_setup_git_observations.py::test_selected_setup_reads_native_hooks_path_and_raw_head`
- `packages/aitm-core/tests_tooling/test_setup_state_filesystem.py::test_setup_provision_preserves_modes_on_retry_and_requires_existing_parent`
- `packages/aitm-core/tests_tooling/test_setup_state_filesystem.py::test_setup_reads_exact_bytes_with_distinct_receipt_and_ignore_symlink_behavior`

The category catalog has zero additional macOS-only selections versus
the original inventory. These routing changes use Linux for the new
scope. The approved C04 host roster and isolated scheduled macOS and
Windows lanes retain their existing evidence and schedules.
