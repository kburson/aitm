# #866 delivery plan and checklist

- Closure owner: implementing Codex agent. Target: `trunk`. Initial base `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55`.
- Rank 115 and closed dependency #642 verified on GitHub. Native admission returned empty hold, infrastructure and queue. Authenticated observations published in `fca37bf4e93b804db9d4e7a0151243de43097598`.
- [x] Accept independently reviewed design and plan. [PASS](../design/reviews/independent-design-review.md).
- [x] Extend receipt admission and attribution. Test exact occurrence, matching boundaries, duplicates, conflicts and historical compatibility.
- [x] Compute and expose measured intervals and coverage. Test the 4-hour reference case and decimal variance, concurrent and overlapping waits, release and resume, incomplete evidence and independently verified cost.
- [x] Add validated snapshot and HTML readout. Preserve rendering of earlier valid snapshots. Rebuild dashboard from a pinned planning tree and verify the user-facing case.
- [x] Publish a draft PR, validate the exact head with local and hosted checks and trusted verifier, and obtain independent source review against passing CI.
- [x] Re-run native admission, read back eligibility, merge, verify landed source and write signed retrospective. Apply Linked PR and Agent Cost table, close issue, set Done and verify both.

## Test checkpoint

Draft [PR #1044](https://github.com/kburson/aitm/pull/1044) against `trunk` at `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55`. Head `d24934f559df22b7f5d70d3545a916aaebd4a917` and candidate tree `bd2c81f5f69e96ceb5959b9bf16beff9f254242c`.

Local checks passed 1,950 Core unit tests, 112 dashboard and board tests, changed-path Ruff checks, and a Chrome readback of a pinned synthetic planning tree. The Chrome result showed 4 h estimated, 3 h 30 m clock, 20 m engaged, 3 h 10 m idle, 0.3333 agent-hours, 30 m under estimate, $2.95 from a synthetic verified billing fixture, zero unclassified time, and the exact UTC release timestamp. Added seven isolated unit tests and no integration tests. The pre-change Usage and tooling sweep catalog classified 418 of 3,547 items as integration. That catalog excludes Core.

## Replacement candidate

The independent preliminary review requested changes on the first candidate. The replacement head is `55f1150e006a921f011387bb499e145228f912e9`. Local dashboard and board verification passed 116 tests. The synthetic Chrome readback passed again. [Source findings and rework](../attachments/delivery/pr-1044-source-review.md)

## Review checkpoint

Independent review and the gate-control disposition passed on the exact tested tree. The delivered verifier authenticated the signed CI run, its exact base and head, and the two coverage floors. Native admission returned an empty hold, infrastructure, and queue. [Independent review](../attachments/delivery/pr-1044-source-review.md) · [Trusted CI receipt](../attachments/delivery/pr-1044-trusted-ci.json)

## Landed delivery

The merge and reviewed tree were verified on `origin/trunk`. [Implementer retrospective and Agent Cost](../retro/delivery.md). GitHub readback confirmed issue #866 closed as Completed at `2026-12-06T05:20:08Z`, project status Done, and native Linked PR #1044. Planning recorded the Done checkpoint at `2026-12-06T05:20:25Z`.
