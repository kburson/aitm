---
story: 1447
level: "xpr"
artifact_path: ".aitm/stories/014/1447/design/draft.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1447-design-xpr-01"
artifact_digest: "sha256:cc83fbe28f33c8e6acc66d4d6038f033a47945253bb5fac29968fff8583e99f7"
finding_ids: ["D1"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Kind: design. Digest: `cc83fbe28f33c8e6acc66d4d6038f033a47945253bb5fac29968fff8583e99f7`. Reviewer: Grok 4.7 High, independent. Codex is author and responder. Round 1.

## Open findings

### D1 — Empty inventory is pinned, then blocks the required recovery

The authority section freezes “an invariant empty issue inventory before creation” inside the pilot grant, then says missing, expired, or changed facts cannot authorize creation or recovery.

The required proof drops the POST response, restarts, and recovers the created issue by observation. That inventory is no longer empty, so a literal reading treats the grant as changed and refuses recovery. The later singleton-marker rule never becomes reachable. “Before creation” does not override the recovery sentence, because the inventory is listed with the pinned facts.

Required change: recheck these on both create and recovery: disposable scope, the approved shared-epic intent except Core’s operation id, issuer, `refs/heads/trunk`, policy SHA-256, expiry, and the stored generation-one claim. State that empty inventory and an empty claim predecessor authorize only consumption and the single send. After a durable consume, success is allowed only for one exact marker with the matching durable binding, current scope, and current authorization. A singleton issued inventory is the success observation. Expiry, policy drift, a foreign scope, visibility drift, ambiguity, and a missing binding still fail closed and must not write again.

## Other open findings

None.

## Why the rest can stand

Private Host checks stay in place for every existing caller. `PilotDraftIssuer` is an explicit `main(draft_issuer=...)` port: no toggle, discovery change, child path, new coordinator, or live authority. The claim uses the stable draft semantic key. Durable consumption and readback come before one non-retrying POST. Drift after consumption strands the claim. Resume is observe-only, including when evidence is temporarily hidden. A receipt is not authority. The boundary is one installed parent, file-only Git, a local simulated transport, negative controls, and redacted evidence.

This review stops at the document. Acceptance needs a revised design digest that closes D1.