# Capture qualification and input-policy unit coverage implementation plan

> Use executing-plans after independent review of the exact plan. Track test and verification steps in the execution record.

**Story:** [#640](https://github.com/kburson/aitm/issues/640)

**Goal:** Increase both unit-only line and branch coverage in `packages/aitm-core/src/aitm_core/verification/capture.py` with tests that would fail for a plausible wrong result or side effect.

**Strategy:** Unit tests exercise the production decision with literal inputs and limited doubles at external boundaries. Keep test expectations independent of production helpers. Preserve existing integration witnesses and their classifications. Follow the [#635 pilot](https://github.com/kburson/aitm/issues/635). External adapter migrations and real-runtime qualification follow the [#646 inventory](https://github.com/kburson/aitm/tree/240e322cfed39ee24fd82458b16e20e60876648c/docs/architecture/external-interfaces). Reconcile changed seams with their owners before implementing.

**Baseline:** The exact macOS arm64 run at `240e322cfed39ee24fd82458b16e20e60876648c` passed 1,495 Core unit cases. This module covered **69/223 lines (30.94%)** and **11/80 branches (13.75%)**. There were 15 Core integration IDs collected separately. [Exact baseline counts, missing lines, and arcs](../../636/attachments/2026-12-02-unit-coverage-audit.json)

## Audit

`packages/aitm-core/tests/unit/test_c33.py` covers canonical model and path rules. Existing C38 unit seams replace `_source` and `_tracked`, so their tests do not qualify acceptance of a nonempty pinned source or rejection of unqualified index entries. The C33 integration witness covers actual file copying, links, confinement, modes and sealing. Retain that proof with #660. Use current fake Git seams for reads that #648 owns. No live Git, worktrees or native file-confinement claims in this plan.

## Implementation slices

- [ ] Extend `packages/aitm-core/tests/unit/test_c33.py`. Add `test_source_requires_exact_current_binding_and_pinned_tree` using a typed current implementation binding, exact admitted policy, matching HEAD and an ancestral pinned commit. The strict fake repository returns `H app.py` as a NUL-delimited index row, clean diff and a known tree. Assert the exact `SourceSnapshot` commit and tree. Add `test_source_refuses_unqualified_authority_or_index[stale-policy|detached-head|unrelated|skip-worktree|assume-unchanged|dirty]` and assert the current reason and no downstream tree read after refusal. Keep `_source` real and supply repository/Workspace observations.
- [ ] Add `test_tracked_inputs_preserve_pinned_bytes_and_executable_bit` for real `_tracked` and `_tracked_files` (`capture.py:124–150`). Return independent NUL-delimited tree rows with modes 100644 and 100755 plus binary fixture bytes containing a NUL. Assert exact paths, SHA-256, origin, bytes and executable bit. Add `test_tracked_inputs_refuse_unsupported_mode_or_missing_blob[symlink|submodule|missing-blob]`, asserting the exact path in the refusal. Assert the fake blob read is addressed to the pinned tree where applicable.
- [ ] Add `test_extra_declarations_are_case_sensitive_and_each_must_match[matched|unmatched]` on real `_extra_paths` (`capture.py:153–174`). Provide `Fixtures/A.txt` and repeated `fixtures/a.txt` in fake tracked/untracked NUL output. Pattern `fixtures/*.txt` selects the lowercase path once. A second unmatched declaration must refuse even when the first selected a file. In an isolated source copy, bypass the skip-worktree refusal or make glob matching case-insensitive to confirm the corresponding assertion fails.
- [ ] Run the 13 new exact IDs and the existing C33 and C38 units. Rerun full Core unit coverage. Keep export staging and tamper policy as another candidate slice if measurable gaps remain. Keep physical confinement and inode/mode proof with the existing C33 integration witness.

## Verification and acceptance

- [ ] Get independent review of the exact plan before the first test edit. Verify intended production inputs and fixtures still match current source. If current source, tests, or the catalog have moved, refresh the baseline before comparing.
- [ ] From the repository root run the focused pytest node IDs from the plan with the package pytest config, `--rootdir .`, and `-p no:cacheprovider`. Use temporary directories only for controlled inputs. Check Ruff lint and format for touched files. Use temporary source perturbations only as described in the slices and leave them outside the delivered patch.
- [ ] Run `python -m tools.ci.unit_test_floor aitm-core` from the locked Core Python environment. Capture the exact integration IDs using collect-only and compare the sorted IDs with the baseline. Preserve the same integration set on each measured host.
- [ ] Run complete unit-only coverage before and after with CPython 3.13.9 and coverage.py 7.17.2, using all of packages/aitm-core/tests/unit with its process/socket guard. Run `uv run --locked --package aitm-core --with coverage==7.17.2 python -m coverage run -m pytest` with the package config, root, node selection and `-p tools.ci.pytest_evidence`. Set `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Set `COVERAGE_FILE`, `COVERAGE_RCFILE` and `AITM_CI_PYTEST_EVIDENCE` to scratch files. Use the saved branch, parallel, relative-file, subprocess and source settings, then combine and export coverage JSON. Record exact passed IDs, covered line and branch counts and denominators, and the newly covered behaviors.
- [ ] Accept this slice when the planned focused cases and complete unit collection pass, both module covered counts rise at the same denominators, and the retained witnesses keep their existing inventory. Record gaps still open by behavior. These local comparisons use unit coverage only.
