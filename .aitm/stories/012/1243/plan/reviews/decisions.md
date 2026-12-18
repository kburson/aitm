# #1243 · Independent planning review

[Specification](../../design/self-adoption.md) · [Implementation plan](../implementation.md) · [Epic](https://github.com/kburson/aitm/issues/1243)

## [Round one](grok-1.md)

Grok 4.7 requested changes to both artifacts.

| Finding | Disposition |
| --- | --- |
| Configuration compatibility | The owner’s two-file request supersedes the earlier single-file constraint for this adoption. Legacy installations and historical replay remain supported. |
| Delivery clock | Apply the qualified cycle window to each subject, including the epic. Union overlaps, subtract pauses, keep allocations separate and round once, half-even, to four decimals. |
| External edits | Direct adoption is proposed for priority and rank only. Other fields need validation at the source or separate authority. Always explain choices and permit deferral. |
| Six children and the four-hour limit | Retain the six manual bootstrap stories with preliminary implementation budgets. No oversized native pickup or retrospective fabrication. |
| Parallel ownership | #1244 freezes the interface. #1246 owns transport. #1247 owns source and field mapping. #1248 integrates. |
| Disposition approval | Treat the seven observed options as inventory. Require separate mapping approval, with a negative test for missing approval. |
| Example override | Keep effective settings equal in the two shipped examples. Exercise differing values only in fixtures. Test malformed and non-blob overrides. |
| Recovery and pilot | Preserve #1237 operation and event shape, recovery checkpoint, no-send replay and lost-response tests. Use a distinct pilot outside the bootstrap work. |

An additional source check found an existing competing writer in [Sync Blocked-By](https://github.com/kburson/aitm/blob/bcd4add84/.github/workflows/blocked-by.yml). Fence its planning and field writes for managed targets during the handoff.

## [Round two](grok-2.md)

Grok requested clarification of six points. The revised documents make the REST field definition authoritative when GraphQL omits options, express Actual as a single duration conversion with one rounding step and allow only deferral during the freeze. Any scoped repair requires a separate release, revalidation and renewed freeze. The current blocker writer stays active until explicitly switched in #1249. The plan tests frozen decisions and moves joint integration to #1248, leaving #1246 and #1247 independent against the #1244 contract.
