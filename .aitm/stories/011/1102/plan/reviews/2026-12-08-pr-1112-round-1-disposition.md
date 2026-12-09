# #1112 source review round 1 disposition

The independent review issued FAIL on head `c4323082f50935b58d4004142901355f48b2de36`, tree `13ea615db85049c17bb8cf8941092c6e5bb146c5`, synthetic merge `ee3dd3515297b8fedbf6979992a63277ceda2a90`. The local replacement is `53f53dab69e05f941e5ec38e7101992580cdde65`, tree `77b7fa41e4a67db27f0c1fa328e007991732ded5`. Only `rules/provisional_plan.py` (blob `8f66de548499248e05ce5b5bd0b9864f79c57685`) and `tests/unit/test_provisional_plan.py` (blob `f5f2e18a0f7aedcf4ae376f77941468c47c4e6f6`) changed. [Independent round-one verdict](2026-12-08-pr-1112-source-round-1.md)

## Auxiliary deletion reproduced and repaired

A valid C26 operation from the genuine producer was altered in an isolated fixture to include an auxiliary capsule path with an explicit pinned-absence read and a `BlobWrite(content=None)`. The prior comparison treated an unrecognized path and a null operation as equal because `expected.get(path)` returned None. The exact predecessor returned PASSED. The replacement requires declared membership, non-null byte equality and a pinned absent destination. The same operation retains C31’s unavailable result, and the authentic capsule succeeds.

- RED SHA-256 `b8f5f8fd93c732ea493e9cbc4b7d8e1f959a3816e32e292058bb2e3ae6ef2b75`
- GREEN SHA-256 `8dfabe009fdcf51241675f705ffc12bae5c728ea3700ddd52d690f41d416541c`

## Measured activity finding counterverified

The exact original `rules/trips.py:324` places the provisional callback inside `if observations is None`. The entire file is unchanged at blob `cfc57b738aef12034a0815107c346640d2f5e2be`. The new `test_known_empty_activity_stays_on_the_existing_c31_path` supplies an observed empty tuple with an eligible provisional attempt and a spy that fails if `permits()` is invoked. Real C31 returns PASSED with no `activity-unknown` reason on both heads. Existing measured-overrun enforce and advisory controls continue returning `time-limit`. This countercheck was green before the production repair.

## C26 refusal and conflict pinned

The incumbent `test_c26_acceptance.py::test_each_level_must_review_the_same_final_content` covers ordinary exact-content matching. `test_c26_acceptance.py::test_acceptance_checks_retained_read_set_before_publishing[authored content moved-conflict-authored document changed]` covers the existing authored read hold. The new `test_provisional_plan_acceptance_keeps_existing_c26_holds` runs the real C26 evaluator and acceptance producer against the active provisional fixture and the existing policy fixture. A later Plan with stale SAR returns `refused / missing review levels`, and movement of authored bytes after the qualified digest returns `conflict / authored document changed`. The publication spy reports neither reached C31, and the prior snapshot, journal and attempt remain the same. Both counterchecks passed before the product change.

The selected replacement requires its own authenticated hosted checks, trusted verifier and independent source verdict.

## Replacement verification

The exact replacement passed 251 locked non-editable focused cases, including the installed no-seed witness, and 3,897 Core unit cases. The repository gate verified all 87 protected line and branch floors above 90%. Ruff, formatting, Git whitespace and the base-pinned external-call scanner passed. [Focused](1102-product/round-1/focused.log) · [Core units](1102-product/round-1/coverage/tests.log) · [Coverage](1102-product/round-1/coverage/core-floor.json)

- Focused log SHA-256 `ce35ccd58fd557f87a4ac3e9ffb0d703701a1fad32b349b6b7b26e45ecc87250`
- Core unit log SHA-256 `722c3fd5feee659416d6f88e89241cf537f9d739f9819860bcbbd888aaa5fd8d`
- Protected floors SHA-256 `134641852cd1274f8867dd1a7486f34de80ce3ce5842b5cf31aaf26c0e0fb248`
