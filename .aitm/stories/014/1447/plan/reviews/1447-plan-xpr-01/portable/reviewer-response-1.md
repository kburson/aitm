---
story: 1447
level: "xpr"
artifact_path: ".aitm/stories/014/1447/plan/draft.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1447-plan-xpr-01"
artifact_digest: "sha256:5cebe430b63c24cbe9375f9543827c28e49aa2b1cecd299637747234c09aeef7"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

# Plan XPR round 1 — REVISE

Kind: plan  
Digest: `5cebe430b63c24cbe9375f9543827c28e49aa2b1cecd299637747234c09aeef7`  
Reviewer: Grok 4.7 High, independent of Codex  
Design pin: `cc83fbe28f33c8e6acc66d4d6038f033a47945253bb5fac29968fff8583e99f7`  
Verdict binds to the TARGET bytes supplied in this request.

## Original decision

REVISE. Open findings remain. This document stage does not authorize implementation.

Trunk pin, private Host refusal baseline, `draft_issuer` opt-in, private per-call host, isolated fakes, file-only Git, durable SQLite, dropped-response resume, one PR, and leaving #1402 open are sound.

## Findings

### F1 — Claim binding can admit a second create

Step 3 binds “one stable claim to canonical grant and operation plus request” and reuses the current marker helper. The required exclusivity key is the stable draft semantic key. The durable stored digest must bind the grant, the actual reservation, the claim token, and the ordinary request digest. Consume that claim once, require a matching readback, and run the publication predicate before the single send. “Operation” is the intent field Core may generate, so the current sentence can be built as an operation-id key or as a digest that omits the reservation or token. Resume can miss the ledger row, or another graduate can send again. Rewrite step 3 with those two bindings.

### F2 — Empty inventory and unrelated rows are unenforced

The grant invariant is an empty issue inventory before creation. Before consumption and again before send, a nonempty inventory must fail closed with zero POSTs. On acceptance, any unrelated row, ambiguity, partial read, or missing proof must fail closed. Step 2’s duplicate, foreign, and malformed evidence cases do not cover a preexisting unrelated issue. Step 4’s “issue 1” only shows an empty fixture on the success path. Add the negative and the zero-send outcome to the isolated tests and the installed replay.

### F3 — Installed proof misses the story’s rejects

Story acceptance through installed Core requires recovery after one dropped create with zero resends, plus rejection of a foreign target, visibility drift, an expired grant, and a duplicate match, with the claim and a redacted receipt. Step 4 checks TimeoutError, hidden and duplicate views, one claim, and one create. It does not require the foreign-target, visibility-drift, or expired-grant rejects on that installed path. Also record the failing private-refusal baseline, exact build, pinned inputs, observed effects, and measured effort beside the sanitized receipt. Provider fakes do not satisfy this proof.

## Resolved

None. Round 1.