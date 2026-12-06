# PR #1044 independent source review

December 5, 2026. The registered peer-review process returned `APR_PRIMARY_AUTHORITY_UNAVAILABLE` for this clone. A separate Codex reviewer performed the off-platform source check, following the documented route used for #468. The reviewer had read-only access and submitted no native GitHub review.

## Initial head

Head `d24934f559df22b7f5d70d3545a916aaebd4a917`, target base `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55`. **Changes requested** in preliminary review. Initial [hosted CI](https://github.com/kburson/aitm/actions/runs/47611565581) and [Core CI](https://github.com/kburson/aitm/actions/runs/47611565539) passed for this superseded head.

- Require matching final assignment project and attempt for delivery, and retain the proof that established its timestamp.
- Refuse a release that supplies the wrong timestamp endpoint, including a partial observation.
- Require comparable estimate scope and an estimate revision through pickup for clock variance.
- Retain an open owner request in the audited wait timeline with no inferred idle duration.

## Replacement

Head `55f1150e006a921f011387bb499e145228f912e9`, tree `a36d7a14e4a6cc1ae42e44400abc00ba4c8f53c4`, same target base. The independent reviewer passed all four source fixes and ran nine focused clock tests on this exact checkout. The implementing agent separately passed 116 dashboard and board tests and repeated the Chrome reference readback. The replacement adds four isolated unit regressions. Exact hosted CI and the final independent disposition are pending.

## Exact hosted candidate and gate controls

The independent reviewer returned **Pass** for the replacement head after authenticating the two hosted runs and the merge ref. GitHub's synthetic merge `4426ed04a42c7c01e3bd18beced23634dad42305` has exactly the reviewed base and head and tree `a36d7a14e4a6cc1ae42e44400abc00ba4c8f53c4`. All six [canonical CI jobs](https://github.com/kburson/aitm/actions/runs/47611963051/attempts/1) and all eight [Core CI jobs](https://github.com/kburson/aitm/actions/runs/47611963054/attempts/1) passed.

The reviewer separately returned **Pass** for the gate-control delta on that same tree. The only gate-control change was `tools/ci/category_sweep_catalog.tsv`. It adds ten dashboard tests to the fast-unit category on Darwin and Linux. The reviewer matched all ten to exact-head pytest collection and confirmed that existing catalog rows and all other gate controls retain their base identities. The delivery owner accepted this disposition for the trusted verifier's reviewed-tree input.
