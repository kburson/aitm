---
story: 1447
level: "xpr"
artifact_path: ".aitm/stories/014/1447/design/draft.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1447-design-xpr-01"
artifact_digest: "sha256:d259c9b8b33b8ab67248ce82ae19dca21a9f29684dff484e57933ef4b922de7f"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Kind: design. Digest: `d259c9b8b33b8ab67248ce82ae19dca21a9f29684dff484e57933ef4b922de7f`. Reviewer: Grok 4.7 High, independent. Codex is author and responder. Round 2.

## Open findings

None.

## D1 closed

The grant now pins the disposable scope, the shared-epic intent, issuer, `refs/heads/trunk`, policy SHA-256, and expiry. Inventory is named as a phase-specific precondition outside the grant.

Both create and recovery recheck scope and visibility, the approved intent except the operation ID, issuer, trunk ref, policy, expiry, and the published generation-one claim. Missing, expired, or changed authority authorizes neither path.

Empty inventory and no previous consumption permit the one atomic consumption. Empty inventory after that fresh consume permits only its single send. Recovery does not require an empty inventory or an unused key. The only success inventory after consumption is one exact issue with the matching durable binding and current authorization.

That is the dropped-response path: one send, a fresh process, and observation of the singleton with zero further writes. A hidden or missing issue stays pending and observe-only. Expiry, policy drift, a foreign scope, visibility drift, ambiguity, and a missing binding still fail closed.

## Remaining design

Private Host checks stay for every existing caller. `PilotDraftIssuer` is the explicit `main(draft_issuer=...)` port. There is no toggle, discovery change, child path, new coordinator, or live authority. The claim key is the stable draft semantic key. Consumption and readback precede one non-retrying POST. Drift after consumption strands the claim. A receipt has no authority. The proof boundary is file-only Git, a local simulated transport, negative controls, and redacted evidence.

This review stops at the document.