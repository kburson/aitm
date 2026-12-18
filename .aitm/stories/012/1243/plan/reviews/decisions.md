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

## [Round three](grok-3.md)

Grok requested changes to both documents. All five findings were accepted.

- Keep closure and projections inside the guarded pre-seal sequence. Audit only after publication.
- Compare complete GraphQL lists only. Cover incomplete responses with isolated fixtures against the REST authority.
- Refuse managed Restore and Adopt before verified handoff, even with credentials.
- Review final-tip rehearsal and both profiles before authorizing the five-hour live window. Abort on drift.
- Preserve config admission checks and test the exact cycle, endpoint and rounding rules.

## [Round four](grok-4.md)

Grok requested changes to both documents. All five findings were addressed.

- Separate the pilot and subsequent native deliveries from all seven manual bootstrap closeouts.
- Specify live paginated REST retrieval, exact field and option parsing and proof on the installed provider.
- Offer only legal actions and explain required repairs.
- Close #1245 on isolated rehearsal. #1249 owns final entry testing after #1248 and must re-estimate entry work separately from its live window.
- Admit refs and ancestry before selection. Check blob mode within the ordered candidate probes. This refines the sequencing in round three.

The spec now keeps the owner's priority requirement separate from mutable board rank. See [project readback](../project-readback.md).

## [Round five](grok-5.md)

Grok requested changes to both documents. All five findings were addressed.

- Updated #1243 and #1249 issue scopes to explicitly reserve native Done for the independent pilot and later work.
- Added the observed REST array projection with original field and option types. A complete REST definition can stand alone.
- Named both admission callers and their legacy-absent tests.
- Compare final replay to a freshly generated final-tip declaration, never the preliminary fixture digest.
- Tie the parser fixtures to the captured shape, reject lookalike keys and test exact operator actions and repair guidance.

## [Round six](grok-6.md)

- Named the external leaf and epic pilot and manual closeout directly in both acceptance checklists.
- Rechecked REST directly. The response really contains options[].name.raw. Retained the entire observed field object and specified how to compare optional GraphQL scalar names and field identities.
- Added a hermetic transport-to-parser test at first integration in #1248.
- Specified direction labels, exact repair by class and a negative test for reuse of a scoped release.

## [Round seven](grok-7.md)

Grok accepted the specification. The plan now explicitly accepts extra metadata in the unchanged REST sample and holds on missing, renamed or mistyped required fields. The cross-module test still passes client output directly to the parser.

## [Round 8](grok-8.md)

Grok 4.7 accepted both the specification and implementation plan. Reviewed digests match the published documents. Acceptance covers planning only. Implementation, migration and production activation remain future work.
