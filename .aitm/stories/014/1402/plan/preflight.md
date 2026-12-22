# #1402 · Read-only dependency check

2026-12-22 UTC · Backlog · [Repair sequence](../../../000/1/plan/2026-12-22-self-adoption-replan.md)

The private installation from trunk ef367568f32a01fd5f0e5350e7ecea676a80d65a ran inventory and mapping against a disconnected file-only copy of planning 8aaeb5f58da7e8e42070e40877050d5b45c4e89b. Local and remote planning tips agreed before copying. Any new tip requires a fresh check.

- 804 stories and 9,530 source events. Mapping reported 9,527 events and the #1399 audit verified the three historical reconciliation records, 744 parent relationships and 1,437 dependencies.
- All 52 deviations concerned issuance for #470 through #521. Each unresolved key remained reserved in both checked scopes. No output tree hash was available from this preview.
- Live issue and Project reads still showed Closed and Done for #1243 and #1249 while both planning headers recorded Dev. Preserve the original history. See [#1406](../../1406/plan/findings.md).

This check grants no migration approval. Require #1400 cleanup, #1176 qualification, a fresh inventory, verified restore, all 14 bound guard results and explicit live authorization before switching. No production write or launcher change. #1260 remains gated.
