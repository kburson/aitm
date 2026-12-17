# Dependency map viewer pickup · 2026-12-17

## Static verification

Trunk 34bfe4994817853fdcf930a6446b506b505dee48 contains all four merged PRs. Readback confirmed native links on #264 and all five descendants. D1 used #1233 and #1234, D2 used #1235 and D3–D4 shared #1236. With Graphviz 15.1.1 and AITM_DEPENDENCY_REPLAY_REPO set to the planning checkout, the dashboard suite passed 168 tests and 121 subtests including both historical #133 pins.

## D5 contract decision

#72, #250 and #251 are closed. The installed private Core and viewer 0.1.0 passed the viewer schema check for index version 1. The TypeScript viewer and its CI baseline exist. The [Core row](https://github.com/kburson/aitm/blob/34bfe4994817853fdcf930a6446b506b505dee48/packages/aitm-core/src/aitm_core/index/schema.py) carries identity, state and relationships. It lacks an admitted graph contract for field visibility, lifecycle provenance and directional completeness. The [viewer projection](https://github.com/kburson/aitm/blob/34bfe4994817853fdcf930a6446b506b505dee48/packages/aitm-viewer/src/aitm_viewer/local.py#L101-L141) further filters direct declarations.

Reproduced with two synthetic approved stories in a pinned ReadEvidence input to the installed local.project. Both had valid identity and lifecycle state. Story 2 declared blocked_by [1]. When story 1 declared blocking [], story 2 projected dependencies []. Changing only the reverse hint to blocking [2] yielded dependencies [1]. The map requires edge 1 → 2 in both cases, with a separate disagreement in the first. A missing edge could otherwise imply false readiness.

Core export owners must supply an approved versioned contract for scoped, authoritative declarations, independent reverse hints, containment, lifecycle source and cutoff, visibility binding and per-direction coverage. Viewer adapter owners must consume it before projection and qualify the D2 fixtures through the same admission boundary. Do not infer missing evidence or expose raw planning records. D5 through D7 can qualify locally once this contract is available.

## D8 hosted qualification

Only D8 requires the #258 route under #1171. It also needs completed D7, the applicable M2 issue-link contract, audience approval for the fields and a pinned release identity. Timing and cost parity and the optional general release decision are separate. No hosting or publication was performed.
