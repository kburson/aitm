# #508 composition return to Dev

The C96 source [PR #1070](https://github.com/kburson/aitm/pull/1070) passed its leaf gates and remains the original integration landing. Whole-composition preflight found that C97 carried C83's receipt paths as text but did not bind the final transition transaction to the managed source and parent reservation revisions. A custody or retirement-fence change after resource verification could evade the final CAS.

Qualify the resource attestation with exact managed stream and evidence read expectations at the post-effect frontier. Verify them before entering Dev, include them in the guard and final operation read set, and check them on a CAS retry. Inject an authority or receipt change after verification and show no Dev or attempt event. Preserve the previously verified evidence and qualify the corrective PR before recomposing [PR #1064](https://github.com/kburson/aitm/pull/1064).

[Composition preflight subject](https://github.com/kburson/aitm/blob/f2b754104cf9b187aaf2e4dcb716ca1dc0c8cf92/.aitm/stories/004/485/plan/2026-12-08-pr-1064-composition.json).

[Draft correction PR #1071](https://github.com/kburson/aitm/pull/1071) reserves the same tree as the verified six-child integration head.
