# #1346 · Archived identities can invalidate unrelated links

**Supported at the payload and graph boundaries.** The opt-in candidate omitted the archived stream while retaining a reciprocal reference in another stream. The tree validator accepted the constructed cutover. Whole-graph validation then rejected even a link between two unrelated active stories.

## Reproduction

Use the c46 MemoryReader with seven v0 headers, the committed user workflow and a synthetic declaration. Story 2 has a Done header and a manual delivery witness without a runtime transition. Use active epic 1, sibling 3, prerequisite 4, dependent 5 and unrelated controls 6 and 7. Compare BoundCutoverBuilder.preview with build_cutover byte for byte, materialize the payload in temporary storage, reopen and recover every input from the tree or archive. Run _check_tree in cutover mode, read_graph, checked_relations, pickup basis evaluation and reciprocal link validation.

| Candidate fixture | Held IDs | Result for unrelated link 6 to 7 |
| --- | --- | --- |
| Active child, no snapshot, opt-in off | None | Passed |
| Isolated snapshot | 2 | Passed |
| Parent | 1, 2 | Missing endpoint |
| Parent and sibling | 1, 2, 3 | Missing endpoint |
| Prerequisite | 2, 4 | Missing endpoint |
| Dependent | 2, 5 | Missing endpoint |
| All four relationships | 1 through 5 | Missing endpoint |
| Separate unresolved host | 2, 3 | Passed |
| Separate opaque witness | 2, 3 | Passed |

All eight snapshot fixtures were refused before payload creation on trunk and on the candidate without opt-in. Trunk does not implement the opt-in. The candidate refused opt-in with no snapshot. In every successful snapshot build, only stream 2 was absent. In the two independent host and opaque cases, new links to story 3 were refused by the quarantine check. No pickup succeeded. Missing history or accepted plans also block pickup, so quarantine alone has not been shown sufficient. There was no installed apply, live publication or production migration.

## Scope check

Direct inventory of planning 0e1a3e110 and an independent full Git archive agreed on 765 stories, 720 parent links and 1,402 dependencies. #594 and #595 matched the snapshot rule. Both link to #480, #40 depends on #595 and #594 depends on #39. Traversing the candidate's bidirectional relationships from just those two snapshots reached 600 stories. All 139 initial exclusions reached 601, including #1, #1243 and #1249. A reduced export of headers and events alone inflated the count to 678 because it omitted supporting files. Discard that estimate. These are scope counts for this exact planning tip, not approved migration totals.

## Decision

Hold the candidate archive route. Avoid dropping every connected story. Require proof that a proposed policy preserves active links, excludes unsupported history and leaves unrelated operations usable before considering implementation.

[Execution record](execution.md)
