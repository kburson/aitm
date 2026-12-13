[20:33:57]
Checking is done. I read the plan, the prior review, and `test_wheel.py` and `installed_runner.py` in trunk. I made no edits.

**Design: PASS**
**Plan: PASS**, with no material blockers.

**The prior blockers**
- **No live release needed.** `test_installed_matrix` (`test_wheel.py:265`) needs only `AITM_C59_ARTIFACT_MANIFEST`, an optional manifest digest and `GITHUB_SHA`. It then calls `qualify_wheel` and writes the report to `AITM_C59_REPORT`. Nothing in that path touches GitHub, so the "can't run without a release" blocker is gone.
- **Same wheel and recipe as the hosted runs.** `read_artifact` (`installed_runner.py:102`) checks the manifest digest, the source against `GITHUB_SHA`, the recipe digest and the wheel digest. Installation uses `--require-hashes` and then `--no-deps` on the wheel. It then runs `uv pip check` and the identity probe before and after testing, so the installed wheel's identity is rechecked after the tests run.
- **`reference_legacy` is wired in.** `AITM_C52_REFERENCE_LAPTOP=1` adds `reference_legacy` and turns off the Darwin two-worker setting for `native` (`installed_runner.py:460-467`). `AITM_C51_LEGACY_REPOSITORY` isn't cleared by `_environment`, so the legacy tests receive it.
- **Baseline `PATH` is kept.** `_environment` only prepends the venv directory, which matches the plan's one corrected rerun.
- **The retry rule, owner decision, downstream stories and schema** are all addressed in the amendment now.

**Non-blocking points to fix at execution time**
1. **Manifest filename and digest.** The runner expects a manifest with the keys `wheel`, `sha256`, `source` and `requirements_sha256`. It also expects a recipe file named exactly `requirements.txt` beside it. The plan says "artifact.json" but quotes the digest of `release-manifest.json`, `0f957fd5…`. Confirm that `AITM_C59_MANIFEST_SHA256` is the digest of the `artifact.json` bytes. If the two are different files, using the wrong one fails at `read_artifact` with "artifact manifest SHA-256 differs". It fails closed, so it costs a retry and is not a safety problem.
2. **No report on failure.** The report file is written only after the run succeeds (`test_wheel.py:282`). The plan's "retain failed attempts" has to be done from captured pytest output.
3. **Skipped tests.** The plan requires "no skipped required tests". If `AITM_C59_ARTIFACT_MANIFEST` is unset, the test skips instead of failing unless `AITM_REQUIRE_C59_WHEEL` is set. Set that variable too.
4. **Journal failure.** The "concurrent dispatch journal failure" is not part of the runner. I found nothing in it that records or isolates it, so record it manually.

The coordinator supplied artifact.json digest b3bd4b87b3fc1b0720b84e64c750ea87b1bd0618ddcea05b19ab7ffcecaaeec3 and a mandatory report check. The first failed run is retained locally. Its explain median was 2,404.16 ms against 2,200 ms and the concurrent preparation test refused a transient SQLite journal. The corrected attempt uses normal PATH Git and the unchanged wheel, suite and limits.
