# #469 independent exact-candidate source review

Claude Sonnet 5.5 reviewed the full candidate diff in a separate Claude Code session from the Codex implementer. It passed the initial product review and reviewed every subsequent test-only change. Its final PASS binds head `971219953bf9dae71453f79c753cb7d655de3141` and tree `a753454255458b42bf083b2363c14c823d2cf967`.

A separate coding agent reproduced and held two earlier Task 1 paths. The revised implementation requires a recognized native terminal reason and compares the exact launched session ID with the adapter's native session. Negative tests preserve measured usage on either mismatch. The external reviewer verified those fixes and passed Task 2 rate arithmetic and exact-source handling.

The registered peer-review setup remained blocked by this clone's oversized worktree inventory. This independent provider CLI review used the same cross-provider route recorded in the [accepted document review](469-independent-document-review.md).

## Final independent response

### Verdict: PASS

- HEAD `971219953bf9dae71453f79c753cb7d655de3141`
- TREE `a753454255458b42bf083b2363c14c823d2cf967`

I reviewed the supplied delta line by line. I did not re-run anything. The delta touches only two test files and the catalogue. No product file appears in it, which is consistent with your statement that the product code is byte-identical to what I passed earlier.

## Delta verification

1. **`test_effort_capture.py`.**
   - The four new ids map in order to the four parameter sets: `unsupported-os` (linux), `managed-file` (darwin, managed), `mdm-enrolled`, `unmanaged`.
   - The change only names the tests. Parameters and assertions are untouched.
2. **`test_effort_pinned_amounts.py`, wheel fixture fix.**
   - `_CARD` now comes from `files("aitm_usage")`, and `_BUNDLE` and `_CLAUDE_SOURCE` derive from it.
   - `_load_claude` reads the extract from `Path(__file__).parents[1]/rates/effort/…` of the imported module. The test's `BundleFiles` fake is keyed by those same paths.
   - Under an installed wheel the source-tree path no longer matched the module path, and the fake raised `KeyError`. Both sides now resolve to the same installed location, so the failure is fixed.
   - Behavior under an editable or source-tree install is unchanged.
3. **Parametrize ids.**
   - `test_bundle_rejects_invalid_members` has 23 parameter sets and 23 ids. Each id matches its case, for example `("version","2026-12-06")` as `bundle-predates-claude` and `("cards","codex","version")` as `bundle-predates-codex`.
   - `test_bundle_rejects_source_field_mismatch...` has 14 parameter sets and 14 ids, in order.
4. **Catalogue.**
   - Every old `pathN-…` and `field-value` node id is replaced one for one. Counts are 23, 14 and 4, and the hunk line counts balance (44/44, 10/10, 7/7).
   - Each new id string matches the ids in the tests, and entries remain in lexicographic order within the file.
   - The unrelated `test_effort_pinned_amounts.py` and capture entries are unchanged.
5. **One reclassification.**
   - `test_mixed_report_prices_native_usage_at_pinned_rates_and_preserves_old_bytes` moves from `fast-unit` to `systems-integration`.
   - That fits the test, which builds a real Git evidence repository and drives the CLI in a subprocess.
   - The delta does not touch any cap or policy file, so the integration cap is not loosened. Confirm in hosted checks that the cap still has headroom with one more integration test.

## Disposition of my earlier observations

- **Relative executable.** Resolved. The baseline snippet shows `HarnessCommand.__post_init__` rejecting a non-absolute `argv[0]` or `cwd`. `claude_review_command` and the auth probe both go through it.
- **`_DEFAULT_ENV`.** Resolved. The allowlist holds only PATH, HOME, platform and XDG dirs, TMP, and LANG/LC_*, with no proxy, gateway, `ANTHROPIC_*` or cloud variables. `USER` is the only addition in the controlled command.
- **Proofless replay of a marked revision.** Accepted as designed; non-blocking.
- **`request_usage` and redaction claims.**
  - You report that `request_usage` is always present when the marker is set, and that `rate=None` is forced before DTO dispatch under redaction.
  - These live in the unchanged product code and are not visible in this delta, so I am relying on your statement and the existing tests.
  - The controlled command disables tools, so child merging cannot occur on the marked route. I still treat these as accepted non-blocking items.
- **Fixture route proof and platform scope.**
  - The fixture is a reconstructed replay, backed by separate controlled evidence. Keep that evidence record, with the original digest, linked from the PR.
  - The macOS individual-account scope is documented as the demonstrated limit.

## Blocking findings

None.

Hosted authenticated CI and the trusted verifier remain separate gates. They should confirm the integration cap and the affected coverage.
