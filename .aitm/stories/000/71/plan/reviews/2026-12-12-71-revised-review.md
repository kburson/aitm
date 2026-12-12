# Independent Codex re-grade of #71

| Artifact | SHA-256 | Verdict |
| --- | --- | --- |
| Revised design | `d74e148b696fe58ba9194ab661a940557714feb0d95fae8c091e70301798a3ce` | **PASS** |
| Revised plan | `839d36f70f8c8b3023dc72a537f60a739c1875388fcb56b58e12c9a7aeb52e90` | **PASS** |

Computed both hashes locally and from GitHub's raw file responses at planning commit `720f5d37d49066f2b90c1a953dd7ef1993a54abb`. GitHub reported a valid verified commit signature. The reviewed source checkout remained clean at `44049dbdcb5fd81f2b26cd190c4c6afeadcbe190`, with the original composition comparison against trunk `01f8f64744228f70f4b14fe2d872a49bca5ee989`.

## Disposition of initial findings

1. **Resolved. Credential isolation.** Design line 7 and Plan step 3 separate authenticated staging from installed execution for both hosted and local use. The consumer gets an allowlisted environment, isolated home and Git/GitHub CLI configuration, and no inherited token or agent socket. The plan adds a sentinel test at the actual installed process entry and calls for revalidating staged evidence before invocation. This addresses the inherited environment used by the unchanged C59 runner.
2. **Resolved. Attempt and report custody.** Design lines 5 and 9 and Plan steps 1 and 3 bind the run-scoped artifact to an exact attempt name, numeric ID, archive and receipt digests, and embedded repository, run, head branch and head SHA. The original attempt must have reached the publish reconciliation step. The receipt-producing attempt must complete successfully and upload the receipt. Each attempt has its own controller identity, allowing valid replay after failed receipt retention. Hosted and local results carry the complete receipt and operation identity alongside the observer identity and source-scoped harness. The plan tests mismatched custody and swapped same-wheel receipts.
3. **Resolved. Opt-in execution and reference lane.** Design line 9 and Plan step 3 name the callable, add the files to the existing explicit-use roster, exercise ordinary and direct-file collection, and require a clear diagnostic for an omitted request. They pin the locked driver, full checkout history and hosted containment prerequisites. The reference switch must select the named Darwin environment, pass `reference_laptop=True`, and retain the `reference_legacy` result. The source archive fixes the harness to the approved release source even if the observer checkout advances.

The two exact-source delivery gates and separately authorized #72 publication boundary remain intact. These verdicts cover the revised design and plan. No implementation, live release, or GitHub write was performed during the re-grade.
