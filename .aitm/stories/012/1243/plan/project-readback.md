# Project 24 · Adoption backlog readback

[Current Project 24 ranks for #1](../../../000/1/plan/2026-12-19-1-product-ranks.md) · The table and rank references below are historical. #1243 now ranks 320.

The owner requested this work before the next delivery wave. Project 24 readback on 2026-12-18 UTC confirmed Backlog and P1 on all seven issues, native parent links, direct GitHub dependencies and matching Blocked-By values. Ranks are local to the parent. Existing priorities are unchanged. Estimates are preliminary implementation budgets. The epic amount is the sum of the children.

| Issue | Parent | Rank | Size | Agent-hours | Prerequisites |
| --- | --- | ---: | --- | ---: | --- |
| #1243 | #1 | 283 | Epic | 44 | None |
| #1244 | #1243 | 10 | S | 3 | None |
| #1245 | #1243 | 20 | XL | 10 | #1244 |
| #1246 | #1243 | 30 | XL | 12 | #1244 |
| #1247 | #1243 | 40 | L | 6 | #1244 |
| #1248 | #1243 | 50 | L | 8 | #1245, #1246, #1247 |
| #1249 | #1243 | 60 | M | 5 | #1248 |

## Disposition correction

The earlier #1237 assessment inferred an empty schema from GraphQL. For project PVT_kwHOABCEY84Bq1hZ the query returned zero options for PVTSSF_lAHOABCEY84Bq1hZzhp-w0E. The corresponding REST field definition returned all seven names shown by the owner. Their identifiers are in the [specification](../design/self-adoption.md). The REST item value on #1237 was independently observed as null. This planning work changed neither the previous issue nor the shared schema.

Read the current definition and an explicitly requested item value separately.

```sh
gh api users/kburson/projectsV2/24/fields --jq '.[] | select(.id == 444515137)'
gh api 'users/kburson/projectsV2/24/items/346169992?fields=444515137' --jq '.fields'
```

## Migration rehearsal after intake

At planning commit `665bcf3bfad69d13df397e781cda1cf4471192d3`, Core v0 dry-run predicted unavailable and reported 136 required deviations across 93 stories (84 cutover, 52 issuance). Compared with the pre-intake 134, both additional findings are `unsupported-required-legacy-event` for the manual `core.children.added` records in root #1 events.jsonl line 53 and #1243 events.jsonl line 3. Include both in #1245 regression coverage. Preserve append-only history and repeat the inventory at the frozen tip. This measurement grants no migration authority.

## Resolved rank correction · 2026-12-18 UTC

The initial intake recorded Rank 5. The owner corrected Project 24 item PVTI_lAHOABCEY84Bq1hZzhSl7fs, field 441171765, to 283 and confirmed the intended order. The initial rank incorrectly placed new work before completed siblings. Preserve the intake event as history.

Readback under #1 confirmed completed #522 at 280, #1199 at 281 and #1237 at 282. #1243 at 283 precedes open #1239 at 283.1 and #1240 at 283.2. Adopted the owner's value in planning and the issue description. No board write was needed.
