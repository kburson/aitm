# Project 24 · Adoption backlog readback

The owner requested this work before the next delivery wave. Project 24 readback on 2026-12-18 UTC confirmed Backlog and P1 on all seven issues, native parent links, direct GitHub dependencies and matching Blocked-By values. Ranks are local to the parent. Existing priorities are unchanged. Estimates are preliminary implementation budgets. The epic amount is the sum of the children.

| Issue | Parent | Rank | Size | Agent-hours | Prerequisites |
| --- | --- | ---: | --- | ---: | --- |
| #1243 | #1 | 5 | Epic | 44 | None |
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
