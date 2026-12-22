# #1399 · Migration reproduction and proposed repair

At planning 2b64d1895 the installed mapper refused three required events. At #1171 the prior addition of #1241 is followed by a complete four-child list. #1380 and #1381 supply six and two children respectively. The governing [viewer amendment](../../../000/1/plan/2026-12-21-viewer-delivery.md) and the event shape establish replacement membership. The original v0 records stay immutable. [Scope and evidence](../../../000/1/plan/2026-12-22-adoption-and-release.md).

The #1 header omitted #614 and #1141. Both child headers, the approved parentage event on December 18 and current GitHub relationships agree. Refresh the header from that evidence. Preserve the original event and avoid a duplicate transition.

## Proposed implementation checks

1. Reproduce failure in packages/aitm-core/tests/unit/test_self_adoption_migration.py using synthetic inventory. Cover replacement after additions, removals, subsequent additions, repeated snapshots, stale headers, backdated timestamps and reciprocal evidence. Reject duplicates, booleans, invalid IDs, self-links, malformed shapes, contradictory parents and cycles. Keep unfamiliar required events blocking. Do not reinterpret a recorded event as a native guard result.
2. In migration/v0.py validate the known record shape and fold complete membership in original file order. A snapshot supersedes earlier memberships of that parent. Avoid stale header fallback reintroducing removed edges. Retain line and digest evidence. Check downstream reducers and declaration generation before accepting a mapped event.
3. Compare before and after installed inventories on immutable copies. Require every expected edge, no invented edge, no new unresolved records and no lost raw event. Keep #470–521 issuance restricted unless independently reconciled. A zero cutover-blocker count alone cannot prove migration readiness. Bind a separate declaration and verify predicted tree, apply, restart, replay and restore on copies.
4. Re-estimate and split implementation and rehearsal at refinement if necessary. Require exact independent approval and JIT before coding. No live migration under this defect.
