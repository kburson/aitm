# Independent EP13 amendment review

Grok 4.7 reviewed the complete amendment packet with zero tool calls. Packet SHA-256 is `e121fb7eaedeb5b3994e784ee68d90bfc5d3d492b3924d96b3d6bb98634023a7`.

PASS
Amendment SHA-256 `d7bfa5759d8696abc984c293c6b5d3b5cca29c8631a31839797c10e8b02fb17b` is reviewed against integration base `298467edb41cba639faa6f9283c5351fd0b4c4a9`. The digest is the identity supplied with the candidate. It was not recomputed.

The three round-one gaps now have named producers, facts, and fail-closed history rules that match the accepted C38 independence contract and the C39–C42 delivery order.

Same-attempt recovery has a legal open-attempt fact. Rank 15 owns the installed C16 adapter in `store/workspace.py` and `cli/bind.py`. Initial authority is the existing `core.session.started` implementation fact, and an admitted attempt must agree with that fact on story, attempt, binding identity, initial generation, and pinned source. An active open recovery appends `core.attempt.implementation-rebound` from `models/attempts.py`, registered in `reducers/attempts.py` and `events.py`, in the same operation as retiring `core.session.ended` and replacing `core.session.started`. The reducer admits only the current open active attempt, the matching prior holder and generation, a consecutive generation, and an unchanged pinned source. The three facts must agree before publication or replay grants authority. Allowance, used time, and clock mode stay put. Evidence-only `RecoveryBinding` stays on the closed, `terminal-closed` path.

Predecessor and successor history is complete or unavailable. Membership for a review is every implementation holder of that attempt and source from the authoritative initial session through the review generation, inclusive, including replaced holders. Completeness is checked against the initial boundary and each predecessor/successor link at selection and CAS. A current-holder projection, a missing initial or retired-generation record, and any discontinuous lineage are incomplete and unavailable. A fresh attempt collects only prospective evidence. Planning and evidence-only bindings add no implementers. C57 identity mapping and the explicit unknown relation remain the independence check, so a raw session string cannot prove an alias.

Proof and dispatch ownership is acyclic. #46 defines and emits the versioned verified-delivery proof from ordinary Git observation. #49 consumes that rank-30 proof and has no dependency on #48. #48 emits the same format later for its own managed delivery or single recovery, after durable intent and the current-generation claim, under one clone-common ref-gate acquisition. A dangling object or stale claim authorizes no second dispatch. Product mutation admission stands without a later sign-off. The outer EP13 aggregate still requires #49’s integration delivery before #48’s reviewed delta. Rank 15 depends on #21 and #42, and #45 depends on rank 15, with #45 held until that prerequisite’s reviewed integration, sign-off, and native closure.

The 21.5 to 25.5 hour rollup, the unchanged original child estimates, the held #45 clock, and the Core integration bound remain consistent. One new binding authority/restart node and an extended C35 capture node, with at most one indispensable node per later leaf, stay inside the published floors or the candidate stays draft. That gate is an execution hold, and this planning boundary is fit to enter the existing EP13 Planning and Dev checkpoints.

SCOPE REVIEW COMPLETE
