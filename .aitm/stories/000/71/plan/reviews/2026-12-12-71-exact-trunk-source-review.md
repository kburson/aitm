# Independent composed-source review of #71 and #491

**PASS.** I found no blocking source or composition findings in [PR #1140](https://github.com/kburson/aitm/pull/1140) at the coordinates below. The exact Linux and macOS installed-wheel jobs were in progress when I verified the run. Both jobs and their aggregate remain required for merge.

| Reviewed identity | Value |
| --- | --- |
| Literal target | `trunk` |
| Literal base and observed upstream trunk | `01f8f64744228f70f4b14fe2d872a49bca5ee989` |
| Candidate head | `c86d59059a158cc305ea1dd219081f467f53cea0` |
| Candidate and tested tree | `dd806e33ff4ecf0d81ee6c017eadf8b9ca87165f` |
| GitHub tested commit | `1f179978b6d8d6a29b536b6dd9b0e8b5580392d6` |
| Integration parent | `2dba2e81a4b526bf5eb62d8b69f4fe094d56a6bb` |
| Signed candidate and leaf landing record | `fea22f5e95369fac7c07ca5f68f57e8629f099fb` |
| Signed accepted plan and design revision | `720f5d37d49066f2b90c1a953dd7ef1993a54abb` |
| Accepted plan SHA-256 | `839d36f70f8c8b3023dc72a537f60a739c1875388fcb56b58e12c9a7aeb52e90` |
| Accepted design SHA-256 | `d74e148b696fe58ba9194ab661a940557714feb0d95fae8c091e70301798a3ce` |

I read the exact planning files and reviews by commit from GitHub, checked the commit signatures as valid, and recomputed the plan and design hashes. The published plan re-grade and corrected leaf source review match the local reviewed copies byte-for-byte. The signed candidate coordinates match upstream PR metadata and GitHub's tested Git object. The candidate's ordered parents are integration then trunk. The synthetic test commit's ordered parents are trunk then candidate, with the same reviewed tree.

## Landed evidence

All five landings are verified GitHub merges to the same integration branch and are ancestors of the exact candidate. I recomputed their trees locally and matched them to both signed planning records. The #71 leaf merge's parents are its exact accepted base and source head. That merge, its accepted head, and its GitHub-tested commit share the accepted tree.

| Issue | PR | Merge | Tree |
| --- | --- | --- | --- |
| #68 | #1154 | `129e8c05a4d0e17ddd43b50e3658f85e8c141652` | `5d8eed837a98ddbc79b8f8d8d80d1fa858cb8dd4` |
| #1158 | #1160 | `be6beb0c0a575b564c2c2222d5db0a53441e42d0` | `bab8dae9c2187976eedf4895b8062f93f288e7f0` |
| #69 | #1155 | `55a0428a4c10cdd35fbaf622e08435a40f6d82ae` | `c8e67116fdd09f8562cb8c18f05065a0983a86d2` |
| #70 | #1163 | `44049dbdcb5fd81f2b26cd190c4c6afeadcbe190` | `ebb7c65b92b0a06eb9b2ec4e1b73522a6fa962ad` |
| #71 | #1164 | `2dba2e81a4b526bf5eb62d8b69f4fe094d56a6bb` | `4eed77189a6d80d0819530838c820ff3945ffffa` |

## Composition and behavior

- An independent `git merge-tree` from the two candidate parents found conflicts only in the Core README and external-call policy. The exact candidate differs from the resulting automatic merge tree at those two paths alone. Both resolved blob SHA-256 digests match the signed plan. The checkout was clean and both parent-relative whitespace checks passed.
- The README retains the integration parent's Core introduction and tutorial link plus the complete trunk delivery-source instructions. The sole structural change to the latter is its heading level. Both retained composed wheel artifacts embed the complete README. Their version, Python requirement and normalized runtime dependency metadata match the composed package metadata. The locked xdist dependency and its transitive dependency are confined to development.
- A three-way comparison of the external-call policy by complete boundary or fingerprinted call-site identity reproduced the candidate's 325 adapter and 51 runner rows, including each reason. The literal trunk's 323 adapter and 34 runner rows retain identical values. The added rows are the two bounded Git history adapters and the 17 accepted publisher entries. The exact-base external-call guard passed with the repository's file-lint interpreter. The guard's source matches literal trunk.
- In Core CI, the full test plan, locked tooling, Linux containment and result reconciliation remain in place. The trunk shard timeout remains 15 minutes for unit and 25 minutes for each integration lane. The leaf wheel jobs build from the exact synthetic commit, use a manifest hash and require both installed reports to agree on artifact and suite bytes. The composed Python validation passed.
- The services merge retains trunk's typed hosted-validation observation port alongside the accepted native transaction fast path. The latter requires the exact code pin, default repair verifier, concrete repository and planning ref. It rechecks the policy pin, proves candidate object presence and exact parent progression, and reruns last-edge validation. Full validation remains available on the unqualified path. The native validation, Git object and gate code matches the accepted integration blobs.
- All ten paths changed in the accepted #71 leaf, including both release workflows, the checker, C59 runner changes, fixture tests and docs, have identical blob IDs in the exact composition. The source delta against literal trunk brings in performance qualification, the accepted history optimization, candidate packaging and the release preparation/checker. The PR only runs candidate preparation and fixture validation on the release workflows. The publisher write job requires a trunk manual dispatch with explicit publish input and approved wheel identity. Hosted installed-release qualification also requires a trunk dispatch and uses a separate authenticated staging step. The composed PR wheel is bound to its synthetic source and tree. #72 owns authorization, the admitted release commit/version/hash, publication, and qualification of the exact published bytes.

## Validation

- Ordinary [trusted CI attempt 1](https://github.com/kburson/aitm/actions/runs/49048197593/attempts/1) passed. Its verifier receipt binds the exact base, PR head, GitHub-tested commit and reviewed tree. The two reported coverage ratios were 22,743/23,918 and 1,326/1,408, both above 92%.
- The [protected integration and coverage run](https://github.com/kburson/aitm/actions/runs/49048197609/attempts/1) passed on the synthetic commit. The full-suite integration share was 570 of 9,578 tests (5.95%). All 162 protected files exceeded their applicable floors.
- [Core CI](https://github.com/kburson/aitm/actions/runs/49048197654/attempts/1) showed Core Python, all shards, Linux containment and wheel artifact build passing. The separate Linux and macOS installed-wheel jobs were both in progress. [Candidate preparation](https://github.com/kburson/aitm/actions/runs/49048197655/attempts/1) and [disposable checker fixtures](https://github.com/kburson/aitm/actions/runs/49048197749/attempts/1) passed. The live publish and published-install jobs were skipped as expected for a PR.
- I ran the three packaging fixture modules in an isolated locked CPython 3.13.9 environment. They passed 63 tests with one intentional installed-wheel opt-in skip. Core Ruff lint and format, the exact-base external-call guard, and the Git whitespace checks passed.

Use the merge review only with the exact base, head and tested tree above. A change to those coordinates requires renewed validation and review. I performed no repository edit, GitHub write, or release operation.
