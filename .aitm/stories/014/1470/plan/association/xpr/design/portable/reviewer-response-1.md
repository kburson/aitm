---
story: 1470
level: "xpr"
artifact_path: ".aitm/stories/014/1470/design/association-design.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-28T00:04:24Z"
artifact_digest: "sha256:170f2cfa889d3cd59dc9037280c3c3d46afea82fbc309a54c1c639601e5ae6e8"
finding_ids: ["F1", "F2", "F3", "F4", "F5"]
---
## Decision

revisions-requested

## Original response

**Verdict: REVISE**
Digest: `170f2cfa889d3cd59dc9037280c3c3d46afea82fbc309a54c1c639601e5ae6e8`
Round 1, #1470 repair target only. No live authority.

The isolated failure matches the record: #1455 has `documents []`, and the parent check returns “The exact accepted parent plan is unavailable.” Links are reciprocal (`1455` children include `1458`; `1458` parent `1455`; blocked by `1456` and `1457`). `1458` target is `None`. Pausing `1458`, preserving events, and refusing closure stay in scope.

**F1.** With `integration_owner is None` and a target present, `pin_target_parent` raises “A pure aggregate supplies no managed target.” This target states that fact and still requires managed backfill and a target event. Accept the parent association only, and report the delivery target unavailable. Add no owner, branch, or decomposition.

**F2.** Backfill requires `owner.extension is None` and `authorize() is True` (“Explicit target authority is required”). Synthetic authority, and a recovery request that grants no release authority, does not pass that gate. Name the copy-local principal `authorize()` accepts, or stop with no target event.

**F3.** `planning_remote is None` raises “Verified shared planning authority is required.” A disconnected copy does not provide that authority, and this scope forbids provisioning it. Make that absence a hard stop. Require a successful target event only after a pre-existing remote is read back.

**F4.** A repeat with a new disposable source or incarnation raises “The story already declares a different target.” Freeze the same source, target, and incarnations for the no-op.

**F5.** `fd23641b40399bbb715bbb82615925277e1f030b` has no readback in this packet. The rank-30 row appears only in the issue body. Hold that anchor until the object is read back.

End marker 1470