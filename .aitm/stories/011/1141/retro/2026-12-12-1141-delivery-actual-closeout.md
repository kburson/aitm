# #1141 verified delivery measurement closeout

PR #1162 landed on trunk at `01f8f64744228f70f4b14fe2d872a49bca5ee989`. The final candidate `61295f8baf925fee29ad77719803e3702ab99b6e` entered trunk after its independent source review and trusted hosted validation. [Merged implementation](https://github.com/kburson/aitm/pull/1162) · [Exact pull request CI attempt](https://github.com/kburson/aitm/actions/runs/49011847761/attempts/1) · [Post-merge trunk CI](https://github.com/kburson/aitm/actions/runs/49013488812/attempts/2) · [Source review](https://github.com/kburson/aitm/blob/d8927a8ae6897a0ba5e0a76dd11362528f24d2d3/.aitm/stories/011/1141/plan/reviews/2026-12-12-1141-exact-source-review-61295f8b.md)

The installed native epic pilot used two independent child enrollments, hosted attestations, signed Close operations, and producer checkpoints. The two children contributed 1,359,741 ms and 1,330,373 ms. Direct parent orchestration contributed 61 ms. The aggregate Actual was 2,690,175 ms and independent pickup-to-Done calendar time was 2,202,025 ms. A new observer recovered the exact Codex endpoint decision after a lost acknowledgment. Replay returned the same receipt and the transcript recorded one response. [Same-enrollment pilot evidence](https://github.com/kburson/aitm/blob/a7e6032054321897d4459d0edc3405b73b176516/.aitm/stories/011/1141/plan/2026-12-12-1141-independent-native-epic-pilot.md) · [Endpoint receipts](https://github.com/kburson/aitm/blob/9a995a4ccf98c4653a9c59e875287ff597d1ef8a/.aitm/stories/011/1141/plan/2026-12-12-1141-independent-pilot-endpoint-receipt.json)

The Project 24 cutover was verified on 489 safely identified completed rows. It cleared 393 historical Actuals and verified 96 previously blank Actuals. 143 rows were held, including 40 marked Done in Project 24 without matching completion or ownership evidence. The retained rollback manifest has SHA-256 `d105a54c8f4b296d32697f95adfdae8c54c6b4a27676d67709a95e030a2369ea`. The final readback summary has SHA-256 `15e0bd74d5fc033687481f319f0cd5666619393be20d884ca44dc42b39961aa5`. [Project 24](https://github.com/users/kburson/projects/24)

The tracker Actual for #1141 is blank because the project lacks complete evidence for its own delivery. The pilot timings describe the disposable enrolled run. Production recovered gates require a trusted registered endpoint reader.

## Agent Cost

| Evidence coverage | Cached input | New input | Output | Verified billed USD |
| --- | ---: | ---: | ---: | ---: |
| #1141 delivery turns | Unknown | Unknown | Unknown | Unknown |
