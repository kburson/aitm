# AITM coverage below 80%

The successful Linux coverage publication measured `7edfa1c103daff45a568c8cbceed817df5e5fa8c`. [Coverage publication](https://github.com/kburson/aitm/actions/runs/47612758581/attempts/1) · [Coverage site](https://kburson.github.io/aitm/)

The audit compares integer covered counts and denominators against 80%. Percentages in the tables are rounded for display. A dash means the metric has no denominator.

| Component | Files in report | Line below 80% | Branch below 80% | Either | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core | 174 | 13 | 86 | 87 | 12 |
| Tooling | 58 | 26 | 39 | 39 | 26 |
| Usage | 75 | 5 | 35 | 35 | 5 |
| **Total** | **307** | **44** | **160** | **161** | **43** |

Core coverage uses Linux unit tests. Usage uses the full Linux trunk CI suite. Tooling combines CI helper measurements with the board and dashboard test reports. A numeric zero means the report recorded a denominator and observed zero hits in that measurement.

## Core

| File | Line coverage | Branch coverage | Below 80% |
| --- | ---: | ---: | --- |
| `packages/aitm-core/src/aitm_core/aggregation.py` | 91.18% (155/170) | 79.73% (59/74) | Branch |
| `packages/aitm-core/src/aitm_core/attempts.py` | 83.33% (10/12) | 75.00% (6/8) | Branch |
| `packages/aitm-core/src/aitm_core/cli/actions.py` | 72.73% (24/33) | 50.00% (2/4) | Line and branch |
| `packages/aitm-core/src/aitm_core/cli/app.py` | 81.44% (79/97) | 60.71% (17/28) | Branch |
| `packages/aitm-core/src/aitm_core/cli/bind.py` | 95.24% (60/63) | 78.57% (11/14) | Branch |
| `packages/aitm-core/src/aitm_core/cli/deliver.py` | 91.94% (57/62) | 75.00% (12/16) | Branch |
| `packages/aitm-core/src/aitm_core/cli/describe.py` | 95.00% (57/60) | 62.50% (5/8) | Branch |
| `packages/aitm-core/src/aitm_core/cli/doctor.py` | 79.17% (19/24) | 50.00% (2/4) | Line and branch |
| `packages/aitm-core/src/aitm_core/cli/evidence.py` | 87.50% (49/56) | 64.29% (9/14) | Branch |
| `packages/aitm-core/src/aitm_core/cli/expand.py` | 89.36% (42/47) | 50.00% (1/2) | Branch |
| `packages/aitm-core/src/aitm_core/cli/lifecycle.py` | 88.33% (106/120) | 64.71% (22/34) | Branch |
| `packages/aitm-core/src/aitm_core/cli/pivot.py` | 0.00% (0/1) | — | Line |
| `packages/aitm-core/src/aitm_core/cli/plan.py` | 88.24% (90/102) | 77.78% (28/36) | Branch |
| `packages/aitm-core/src/aitm_core/cli/review_import.py` | 88.27% (143/162) | 65.22% (30/46) | Branch |
| `packages/aitm-core/src/aitm_core/cli/review_source.py` | 92.00% (46/50) | 75.00% (6/8) | Branch |
| `packages/aitm-core/src/aitm_core/cli/review_turns.py` | 94.74% (90/95) | 75.00% (15/20) | Branch |
| `packages/aitm-core/src/aitm_core/cli/stories.py` | 56.73% (59/104) | 43.75% (14/32) | Line and branch |
| `packages/aitm-core/src/aitm_core/cli/sync.py` | 85.94% (55/64) | 61.11% (11/18) | Branch |
| `packages/aitm-core/src/aitm_core/cli/test_prepare.py` | 88.89% (40/45) | 75.00% (3/4) | Branch |
| `packages/aitm-core/src/aitm_core/cli/trips.py` | 80.00% (52/65) | 50.00% (5/10) | Branch |
| `packages/aitm-core/src/aitm_core/context.py` | 91.67% (22/24) | 50.00% (2/4) | Branch |
| `packages/aitm-core/src/aitm_core/decomposition.py` | 85.93% (116/135) | 71.05% (27/38) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/intent.py` | 97.18% (69/71) | 75.00% (9/12) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/mutate.py` | 78.46% (102/130) | 54.00% (27/50) | Line and branch |
| `packages/aitm-core/src/aitm_core/delivery/observe.py` | 88.07% (96/109) | 73.53% (25/34) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/proofs.py` | 92.98% (53/57) | 60.00% (6/10) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/reconcile.py` | 76.03% (92/121) | 54.35% (25/46) | Line and branch |
| `packages/aitm-core/src/aitm_core/delivery/record.py` | 89.00% (89/100) | 59.09% (13/22) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/transforms.py` | 88.99% (202/227) | 67.74% (42/62) | Branch |
| `packages/aitm-core/src/aitm_core/delivery/trees.py` | 88.24% (45/51) | 57.14% (8/14) | Branch |
| `packages/aitm-core/src/aitm_core/description.py` | 96.15% (50/52) | 66.67% (4/6) | Branch |
| `packages/aitm-core/src/aitm_core/dispositions.py` | 86.46% (83/96) | 68.75% (22/32) | Branch |
| `packages/aitm-core/src/aitm_core/drafts.py` | 92.74% (230/248) | 79.73% (59/74) | Branch |
| `packages/aitm-core/src/aitm_core/entities.py` | 88.89% (72/81) | 78.12% (25/32) | Branch |
| `packages/aitm-core/src/aitm_core/estimates.py` | 88.89% (8/9) | 75.00% (3/4) | Branch |
| `packages/aitm-core/src/aitm_core/evidence.py` | 83.19% (94/113) | 60.00% (24/40) | Branch |
| `packages/aitm-core/src/aitm_core/execution/executor.py` | 84.77% (128/151) | 55.56% (20/36) | Branch |
| `packages/aitm-core/src/aitm_core/ext/api.py` | 97.80% (89/91) | 75.00% (6/8) | Branch |
| `packages/aitm-core/src/aitm_core/ext/discovery.py` | 85.00% (68/80) | 79.17% (19/24) | Branch |
| `packages/aitm-core/src/aitm_core/graduation.py` | 88.10% (311/353) | 67.92% (72/106) | Branch |
| `packages/aitm-core/src/aitm_core/index/storage.py` | 72.33% (115/159) | 63.89% (23/36) | Line and branch |
| `packages/aitm-core/src/aitm_core/machine/actions.py` | 83.33% (175/210) | 61.43% (43/70) | Branch |
| `packages/aitm-core/src/aitm_core/machine/guards.py` | 85.15% (86/101) | 62.50% (25/40) | Branch |
| `packages/aitm-core/src/aitm_core/machine/kinds.py` | 85.15% (86/101) | 68.75% (33/48) | Branch |
| `packages/aitm-core/src/aitm_core/machine/pickup_basis.py` | 84.30% (102/121) | 60.53% (23/38) | Branch |
| `packages/aitm-core/src/aitm_core/machine/transitions.py` | 82.79% (279/337) | 68.84% (95/138) | Branch |
| `packages/aitm-core/src/aitm_core/models/attempts.py` | 99.22% (128/129) | 75.00% (3/4) | Branch |
| `packages/aitm-core/src/aitm_core/models/decomposition.py` | 93.62% (44/47) | 62.50% (5/8) | Branch |
| `packages/aitm-core/src/aitm_core/models/evidence.py` | 98.93% (277/280) | 78.57% (11/14) | Branch |
| `packages/aitm-core/src/aitm_core/models/identity.py` | 98.61% (71/72) | 75.00% (3/4) | Branch |
| `packages/aitm-core/src/aitm_core/models/source_review.py` | 98.88% (88/89) | 50.00% (1/2) | Branch |
| `packages/aitm-core/src/aitm_core/pivots.py` | 84.09% (37/44) | 61.11% (11/18) | Branch |
| `packages/aitm-core/src/aitm_core/planning_evidence.py` | 70.83% (85/120) | 41.67% (10/24) | Line and branch |
| `packages/aitm-core/src/aitm_core/providers/identity.py` | 91.17% (351/385) | 77.92% (120/154) | Branch |
| `packages/aitm-core/src/aitm_core/providers/local.py` | 85.41% (158/185) | 65.00% (39/60) | Branch |
| `packages/aitm-core/src/aitm_core/relationships.py` | 91.07% (102/112) | 77.27% (34/44) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/acceptance.py` | 88.89% (192/216) | 75.00% (60/80) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/activation.py` | 86.28% (283/328) | 65.45% (72/110) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/importer.py` | 80.67% (192/238) | 62.96% (68/108) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/native.py` | 87.94% (248/282) | 70.45% (62/88) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/source.py` | 86.25% (69/80) | 64.29% (18/28) | Branch |
| `packages/aitm-core/src/aitm_core/reviews/turns.py` | 83.97% (220/262) | 61.61% (69/112) | Branch |
| `packages/aitm-core/src/aitm_core/rules/expansion.py` | 85.10% (354/416) | 61.33% (92/150) | Branch |
| `packages/aitm-core/src/aitm_core/rules/trips.py` | 80.33% (245/305) | 59.15% (84/142) | Branch |
| `packages/aitm-core/src/aitm_core/services.py` | 90.80% (385/424) | 73.88% (99/134) | Branch |
| `packages/aitm-core/src/aitm_core/setup/adoption.py` | 79.25% (84/106) | 52.78% (19/36) | Line and branch |
| `packages/aitm-core/src/aitm_core/setup/doctor.py` | 93.27% (97/104) | 79.41% (27/34) | Branch |
| `packages/aitm-core/src/aitm_core/setup/hooks.py` | 81.96% (159/194) | 77.94% (53/68) | Branch |
| `packages/aitm-core/src/aitm_core/setup/init.py` | 88.10% (348/395) | 70.62% (113/160) | Branch |
| `packages/aitm-core/src/aitm_core/signoff.py` | 90.28% (223/247) | 62.50% (45/72) | Branch |
| `packages/aitm-core/src/aitm_core/splitting.py` | 87.90% (109/124) | 72.50% (29/40) | Branch |
| `packages/aitm-core/src/aitm_core/store/binding_history.py` | 90.52% (105/116) | 65.62% (21/32) | Branch |
| `packages/aitm-core/src/aitm_core/store/bundle_filesystem.py` | 90.77% (118/130) | 75.00% (12/16) | Branch |
| `packages/aitm-core/src/aitm_core/store/managed_files.py` | 77.37% (106/137) | 35.00% (7/20) | Line and branch |
| `packages/aitm-core/src/aitm_core/store/publication.py` | 87.02% (181/208) | 69.12% (47/68) | Branch |
| `packages/aitm-core/src/aitm_core/store/reconcile.py` | 90.41% (66/73) | 73.08% (19/26) | Branch |
| `packages/aitm-core/src/aitm_core/store/remote.py` | 90.04% (208/231) | 79.17% (76/96) | Branch |
| `packages/aitm-core/src/aitm_core/store/repair.py` | 88.24% (105/119) | 61.54% (16/26) | Branch |
| `packages/aitm-core/src/aitm_core/store/state_filesystem.py` | 89.11% (90/101) | 50.00% (6/12) | Branch |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 88.01% (301/342) | 75.00% (111/148) | Branch |
| `packages/aitm-core/src/aitm_core/store/workspace_filesystem.py` | 89.39% (177/198) | 79.41% (27/34) | Branch |
| `packages/aitm-core/src/aitm_core/verification/containment_linux.py` | 77.61% (52/67) | 77.78% (14/18) | Line and branch |
| `packages/aitm-core/src/aitm_core/verification/containment_macos.py` | 60.56% (43/71) | 66.67% (8/12) | Line and branch |
| `packages/aitm-core/src/aitm_core/verification/guards.py` | 88.10% (74/84) | 61.54% (16/26) | Branch |
| `packages/aitm-core/src/aitm_core/verification/lanes.py` | 87.27% (48/55) | 62.50% (5/8) | Branch |
| `packages/aitm-core/src/aitm_core/verification/process.py` | 51.11% (92/180) | 25.00% (15/60) | Line and branch |
| `packages/aitm-core/src/aitm_core/verification/receipts.py` | 92.31% (72/78) | 78.57% (11/14) | Branch |

## Tooling

| File | Line coverage | Branch coverage | Below 80% |
| --- | ---: | ---: | --- |
| `tools/board_sync/blocked_by.py` | 80.49% (198/246) | 70.93% (61/86) | Branch |
| `tools/board_sync/local_sync.py` | 75.12% (157/209) | 71.88% (69/96) | Line and branch |
| `tools/board_sync/qualify_graphql.py` | 90.32% (252/279) | 74.14% (43/58) | Branch |
| `tools/ci/category_sweep.py` | 73.75% (222/301) | 67.65% (46/68) | Line and branch |
| `tools/ci/ci_artifact_custody.py` | 70.56% (151/214) | 60.29% (41/68) | Line and branch |
| `tools/ci/ci_bootstrap.py` | 0.00% (0/164) | 0.00% (0/56) | Line and branch |
| `tools/ci/ci_fast_story_shadow.py` | 0.00% (0/220) | 0.00% (0/34) | Line and branch |
| `tools/ci/ci_incident.py` | 51.72% (135/261) | 24.24% (16/66) | Line and branch |
| `tools/ci/ci_recovery.py` | 37.43% (67/179) | 13.64% (6/44) | Line and branch |
| `tools/ci/ci_scheduled_shadow.py` | 0.00% (0/188) | 0.00% (0/36) | Line and branch |
| `tools/ci/core_shards.py` | 0.00% (0/112) | 0.00% (0/24) | Line and branch |
| `tools/ci/coverage_site.py` | 0.00% (0/310) | 0.00% (0/112) | Line and branch |
| `tools/ci/file_check_filesystem.py` | 82.89% (63/76) | 68.18% (15/22) | Branch |
| `tools/ci/github_rest_qualification.py` | 97.28% (250/257) | 77.27% (17/22) | Branch |
| `tools/ci/github_transport.py` | 85.71% (228/266) | 76.92% (80/104) | Branch |
| `tools/ci/hosted_category_sweep.py` | 0.00% (0/105) | 0.00% (0/14) | Line and branch |
| `tools/ci/linux_git_observer.py` | 0.00% (0/522) | 0.00% (0/216) | Line and branch |
| `tools/ci/linux_git_phases.py` | 0.00% (0/51) | 0.00% (0/2) | Line and branch |
| `tools/ci/macos_git_observer.py` | 0.00% (0/309) | 0.00% (0/116) | Line and branch |
| `tools/ci/native_validation.py` | 0.00% (0/391) | 0.00% (0/156) | Line and branch |
| `tools/ci/path_map.py` | 85.66% (215/251) | 76.74% (66/86) | Branch |
| `tools/ci/planning_relay.py` | 0.00% (0/30) | 0.00% (0/6) | Line and branch |
| `tools/ci/product_shards.py` | 81.94% (118/144) | 66.67% (24/36) | Branch |
| `tools/ci/pytest_launcher.py` | 88.10% (74/84) | 62.50% (20/32) | Branch |
| `tools/ci/scheduled_sweep_flag.py` | 52.63% (210/399) | 18.92% (14/74) | Line and branch |
| `tools/ci/tia/filesystem.py` | 88.05% (280/318) | 72.12% (75/104) | Branch |
| `tools/ci/tia/import_scope.py` | 11.21% (13/116) | 0.00% (0/78) | Line and branch |
| `tools/ci/tia/inventory.py` | 90.29% (251/278) | 78.00% (39/50) | Branch |
| `tools/ci/tia/python_graph.py` | 63.47% (245/386) | 54.21% (116/214) | Line and branch |
| `tools/ci/tia/runtime_filesystem.py` | 93.69% (104/111) | 78.57% (11/14) | Branch |
| `tools/ci/tia/selection.py` | 74.89% (349/466) | 54.00% (81/150) | Line and branch |
| `tools/ci/tia/snapshot.py` | 70.85% (525/741) | 46.79% (131/280) | Line and branch |
| `tools/ci/tia/working_tree_report.py` | 32.31% (63/195) | 1.92% (1/52) | Line and branch |
| `tools/ci/unit_test_floor.py` | 70.67% (53/75) | 60.00% (12/20) | Line and branch |
| `tools/ci/windows_debug_process.py` | 0.00% (0/155) | 0.00% (0/46) | Line and branch |
| `tools/ci/windows_git_observer.py` | 0.00% (0/210) | 0.00% (0/80) | Line and branch |
| `tools/story_dashboard/filesystem.py` | 73.91% (85/115) | 55.00% (22/40) | Line and branch |
| `tools/story_dashboard/planning_checkout.py` | 96.30% (26/27) | 50.00% (1/2) | Branch |
| `tools/story_dashboard/render.py` | 87.61% (205/234) | 77.05% (94/122) | Branch |

## Usage

| File | Line coverage | Branch coverage | Below 80% |
| --- | ---: | ---: | --- |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 92.98% (212/228) | 68.00% (34/50) | Branch |
| `packages/aitm-usage/src/aitm_usage/client_runtime.py` | 95.31% (61/64) | 75.00% (9/12) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/adapters/claude.py` | 84.07% (285/339) | 67.57% (100/148) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/adapters/codex.py` | 89.57% (335/374) | 76.67% (115/150) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/adapters/grok.py` | 86.04% (191/222) | 68.18% (60/88) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/assignments.py` | 93.18% (41/44) | 50.00% (3/6) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/capture.py` | 91.33% (158/173) | 76.32% (29/38) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/export.py` | 89.87% (71/79) | 63.64% (14/22) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/filesystem.py` | 39.22% (20/51) | 5.56% (1/18) | Line and branch |
| `packages/aitm-usage/src/aitm_usage/effort/pinned_cost.py` | 89.23% (58/65) | 75.00% (15/20) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/pinned_coverage.py` | 81.25% (130/160) | 66.67% (52/78) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/pinned_publication.py` | 89.80% (132/147) | 76.79% (43/56) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/pinned_report.py` | 87.20% (218/250) | 75.41% (92/122) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/receipts.py` | 90.97% (141/155) | 72.00% (36/50) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/review_receipts.py` | 93.24% (69/74) | 79.17% (19/24) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/session.py` | 87.83% (332/378) | 70.78% (109/154) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/session_cli.py` | 76.98% (214/278) | 52.44% (43/82) | Line and branch |
| `packages/aitm-usage/src/aitm_usage/effort/session_codex.py` | 84.77% (256/302) | 73.88% (99/134) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/session_codex_child.py` | 89.47% (68/76) | 62.50% (15/24) | Branch |
| `packages/aitm-usage/src/aitm_usage/effort/session_codex_restart.py` | 26.26% (26/99) | 7.14% (3/42) | Line and branch |
| `packages/aitm-usage/src/aitm_usage/effort/session_watch.py` | 70.04% (346/494) | 56.96% (131/230) | Line and branch |
| `packages/aitm-usage/src/aitm_usage/local_ipc.py` | 79.37% (177/223) | 67.74% (42/62) | Line and branch |
| `packages/aitm-usage/src/aitm_usage/monitor_control.py` | 90.70% (390/430) | 77.36% (82/106) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_journal.py` | 92.04% (1110/1206) | 76.42% (295/386) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_recovery.py` | 92.23% (285/309) | 78.43% (80/102) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_registry.py` | 90.98% (1231/1353) | 78.81% (383/486) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_scheduler.py` | 94.10% (255/271) | 78.38% (58/74) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_types.py` | 91.39% (138/151) | 66.67% (24/36) | Branch |
| `packages/aitm-usage/src/aitm_usage/monitor_writer.py` | 91.67% (55/60) | 75.00% (9/12) | Branch |
| `packages/aitm-usage/src/aitm_usage/process_identity.py` | 83.92% (120/143) | 66.00% (33/50) | Branch |
| `packages/aitm-usage/src/aitm_usage/scope_admission.py` | 93.44% (513/549) | 75.34% (110/146) | Branch |
| `packages/aitm-usage/src/aitm_usage/sources/grok.py` | 90.59% (491/542) | 77.55% (152/196) | Branch |
| `packages/aitm-usage/src/aitm_usage/sources/hooks.py` | 84.21% (64/76) | 77.78% (14/18) | Branch |
| `packages/aitm-usage/src/aitm_usage/sources/transcript_directory.py` | 97.87% (46/47) | 75.00% (3/4) | Branch |
| `packages/aitm-usage/src/aitm_usage/supervisor.py` | 84.84% (207/244) | 62.12% (41/66) | Branch |

## Measurement gaps

The report lists these five tooling files without a measurement.

- `tools/ci/tia/baseline.py`
- `tools/ci/tia/controls.py`
- `tools/ci/tia/probe.py`
- `tools/ci/tia/shards.py`
- `tools/ci/tia/working_tree_run.py`

The tracked `tools/qualification/isolated_grok_pilot.py` and the JavaScript in `tools/story_dashboard/dashboard.html` sit outside the report. Their coverage is unknown. Establish an applicable measurement before assigning a percentage to those paths.
