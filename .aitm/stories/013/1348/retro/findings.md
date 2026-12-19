# #1348 · Copying one connected story loses authoritative links

No supported single-story adoption was demonstrated. The installed migrate v0 interface binds a planning tip. It refused a story selector. The tests did not apply a migration.

## Whole history

Read planning 8e6b5072f82dd466ca4ad0232765ca3efd733599 with each executable using --json migrate v0 --dry-run --tip followed by the full revision, --default-branch trunk and --planning-branch planning. Both saw 765 headers. The older build reported 34 cutover findings and 52 issuance findings. The trunk build reported zero cutover findings at inventory and 52 unresolved plan-entry sources affecting issuance for #470–#521. Neither produced an approved payload prediction. An inventory reading successfully is insufficient evidence that apply would work.

## Reduced copies

Export the exact story folders into private disposable Git repositories. Commit each set on planning, create an independent trunk and repeat the read-only inventory at that copy's exact tip. Verify that the planning ref is unchanged.

| Inputs | Unpaired parentage | Unpaired dependencies |
| --- | ---: | ---: |
| #1344 independent control | 0 | 0 |
| #1239 | 1 | 1 |
| #1239 and #1240 | 2 | 1 |
| #1, #1239 and #1240 | 50 | 1 |

#1239 belongs to #1 and blocks #1240. #1240 in turn blocks #1241. Using the trunk installation's inventory_v0 and map_v0, traverse reciprocal parentage and dependencies in both directions from #1239. This reached 600 of 765 stories. An in-memory view retaining these story directories and the non-story inputs yielded 585 parent links, 1,250 dependencies and the same 52 issuance findings. It included #594 and #595 from the [earlier migration investigation](../../1346/retro/findings.md).

The 600 count measures connectedness under that traversal. It is not a minimum migration size. A control with no missing edges has not proved that identity, authority or evidence would transfer. A separate fresh local store issued its own number 1 and could not see #1239.

## Decision

Preserve existing GitHub numbers and the original history. Before designing an importer, try a bounded internal exercise where the original planning record and GitHub issue remain authoritative and a disposable local run supplies evidence only. Require exact mapping, preserved relationships and no duplicate identity or conflicting status. Keep live writes separate.

[Shared evidence and cost](../../1350/retro/execution.md)
