# AITM #70 C53 independent exact-source review

**Verdict: FAIL.** Reviewer: OpenAI Codex GPT-6, independent agent `/root/c53_source_review`. Initial source review only.

| Evidence | Exact revision |
| --- | --- |
| Candidate commit | `d03f60357439502e9257f0081b7454bd86297adb` |
| Candidate tree | `5b236d236096c0a5f44b8d8d398354fd43701022` |
| Immediate parent `codex/491-integration` | `55a0428a4c10cdd35fbaf622e08435a40f6d82ae` |
| Accepted design SHA-256 | `6a3e678af238ad86b53115aba6668cca2a77f2833b3ee4300d26fa6739ad59f0` |
| Accepted plan SHA-256 | `f4efed62952d372b0a27edcb14cfd1cdba7f25b8f4f690ca16a219e2a2d87079` |

Read the exact design and plan and their independent revised PASS. Verified the SHA-256 of both artifacts and the Git commit, tree and literal immediate parent before review.

## Blocking finding

**High (P1) · `tools/ci/core_release.py:249-257` · Draft asset download URLs prevent publication and reconciliation.** The shared draft/published observer demands `/releases/download/core-v0.1.0/<filename>` before it will accept the asset. GitHub can expose a draft asset at the authenticated draft’s `/releases/download/untagged-…/<filename>` address until publication. When that happens, creating the draft and uploading its first asset succeeds; the first observation holds with “lacks the expected verified bytes.” Replay finds the same exact draft and asset and holds before any further write. The fake at `packages/aitm-core/tests/packaging/test_release_workflow.py:89-123` supplies final URLs from the moment of draft creation/upload, which conceals the provider mismatch. GitHub’s asset API supplies an authenticated numeric asset URL as well as the browser URL. During draft reconciliation bind the provider record to that numeric URL, the expected asset name and release-scoped listing, state, size and digest. Require the canonical tagged browser URL when published and retained in the receipt. Cover a fresh draft with a temporary URL, a partially uploaded draft across replay, and final post-publish URLs in the fixture. [GitHub Releases asset API](https://docs.github.com/en/rest/releases/assets) · [MegaMek release workflow’s documented draft asset URL behavior](https://github.com/MegaMek/mm-launcher/blob/main/README.md) · [GitHub CLI draft URL example](https://github.com/cli/cli/issues/11589)

## Validation and scope

- The two prescribed packaging fixtures passed in an isolated project environment, with **37 passed and 1 skipped**. The skipped case was the opt-in supplied-wheel contract. The fixtures ran against the original clean candidate checkout before the implementation owner began remediation.
- A disposable provider test substituted a realistic temporary draft asset URL. Attempt 1 recorded only `create` and the wheel upload and then held. Attempt 2 held with the same two recorded writes, demonstrating the replay blockage. The probe did not access GitHub.
- `git diff --check` passed on the exact parent/candidate range. `actionlint` passed on the new workflow. Ruff passed on the affected Python files, but a shared worktree edit became visible by the end of that lint invocation, so this does not establish exact-candidate Ruff independently.
- Reviewed the controller and archived-source split, trunk/repository/event gates, manifest and underlying byte checks, operation markers, canonical tag peeling, release and asset numeric identity, mutation response handling, publishing-run retention, and the operator guide. The package-local distribution README links the tutorial and reflects the author’s reported sdist-wheel build constraint.
- No live release or dispatch, GitHub writes, mutation against a real provider, or paid reviewer. This is source-review evidence, not hosted validation or qualification of a later candidate.
