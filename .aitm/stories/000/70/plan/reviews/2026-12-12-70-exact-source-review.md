# AITM #70 C53 independent exact-source re-grade

**Source gate verdict: PASS.** Reviewer: OpenAI Codex GPT-6, independent agent `/root/c53_source_review`. This is the single authorized re-grade of the initial P1 finding.

| Evidence | Exact identity |
| --- | --- |
| PR | [kburson/aitm#1163](https://github.com/kburson/aitm/pull/1163) |
| Candidate commit | `6ee67f2c97c44b38b559d602b9dafad7d5785c84` |
| Candidate tree | `ebb7c65b92b0a06eb9b2ec4e1b73522a6fa962ad` |
| Immediate parent `codex/491-integration` | `55a0428a4c10cdd35fbaf622e08435a40f6d82ae` |
| Hosted synthetic test commit | `926dab5b6cdf2fcf379f43897187f2eebfdd2ed8` |
| Accepted design SHA-256 | `6a3e678af238ad86b53115aba6668cca2a77f2833b3ee4300d26fa6739ad59f0` |
| Accepted plan SHA-256 | `f4efed62952d372b0a27edcb14cfd1cdba7f25b8f4f690ca16a219e2a2d87079` |

## Initial finding disposition

**P1 closed.** At `tools/ci/core_release.py:238-269`, an asset from the authenticated release-scoped listing must carry the canonical repository API URL for its own numeric ID, the expected filename, uploaded state, size, and SHA-256. The draft browser URL is immaterial to continuation. Once published, the final tagged browser URL is mandatory for each asset and is retained in the receipt. `tools/ci/core_release.py:290-329` still requires a complete set after fresh publication or replay and preserves the original publishing run. No further source findings in the corrected change.

## Verified evidence

- Confirmed the clean checkout, candidate commit/tree, literal parent, and exact diff. The correction touches the observer and its fixture only. The prescribed isolated packaging invocation passed with **39 passed and 1 skipped**. The skipped test is the opt-in installed-wheel contract. Ruff, actionlint, and exact-range `git diff --check` passed.
- An independent disposable provider used a temporary draft release page and temporary asset browser URLs. Fresh publication returned all canonical tagged browser URLs, and a second run replayed the same receipt without writes. Reconciliation held a pending asset and an asset URL for another numeric ID without writes. Restoring exact evidence completed the partial draft without uploading the wheel twice.
- The independent probe also left temporary browser URLs visible after publication. The invocation and a subsequent replay held without further writes. Once the provider exposed the canonical browser URLs, replay returned the original publishing run and receipt without writes.
- Read the retained trusted ordinary verification for [run 49033036036 attempt 1](https://github.com/kburson/aitm/actions/runs/49033036036/attempts/1). It records PASS on the exact PR head, parent, synthetic test commit and reviewed tree listed above. Read the retained candidate receipt for [Core release candidate run 49033036057](https://github.com/kburson/aitm/actions/runs/49033036057) and independently hashed the wheel and recipe files retained from that run and [Core CI run 49033036055](https://github.com/kburson/aitm/actions/runs/49033036055). Both retained copies match: wheel `1d1ce4bdfe957d6986b2488aebc878a382777b8e2f5b86b973226175c8187696`, recipe `0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd`.
- The separate hosted installed-wheel certification remains a required merge gate under the delivery owner's verification. This verdict is limited to source review. No live release, dispatch, external writes, or source edits occurred during this review.
