---
story: 1449
level: "xpr"
artifact_path: ".aitm/stories/014/1449/plan/repair.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1449-plan-xpr-02"
artifact_digest: "sha256:ac3e8e440b3bdaaa16468d52cddc713d3341aa10fc76c433a2d408dacd7c3272"
finding_ids: ["P1", "P2"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Kind: implementation plan. Digest: `ac3e8e440b3bdaaa16468d52cddc713d3341aa10fc76c433a2d408dacd7c3272`.

### P1 — Claim digest omits prior, version, and publication evidence

Step 4 stores a digest of the "whole repair grant" plus the exact SET payload. The supplied `Grant` has binding, actor, repository, issue node, project, item, field, option, and expiry. It does not include the approved prior option, the approved `updatedAt`, or the child-stream SHA-256.

The design binds that digest to the full repair authorization: those priors, the publication evidence, and the exact SET. As written, a consumed claim still matches after those pins change, so a digest conflict does not hold recovery.

Name a canonical preimage: Core grant and binding, scope, reader and writer, exclusive window, publication revision, child event SHA-256, approved prior option ID and name, approved `updatedAt`, mapped Backlog option ID and name, and the exact Status SET. Keep the claim key to target coordinates plus original publication. Exclude caller, renewal, prior, and version from the key.

### P2 — Two-pin checks can widen signed acceptance

Step 3 shares the #1448 observation checks for the Dev and Backlog pins in `projection_reader.py`. Step 4 calls the Backlog match a "verified" no-op. Today `observe`, `_matches`, and `verified` succeed only for a signed Backlog acknowledgement, and they do not read `updatedAt`.

If the shared check accepts Dev, `verified()` can succeed on Dev and clear Core pending work. Routing the no-op through that path also needs a receipt, which this story forbids.

Specify a separate raw result: Status option ID, exact option name, Owner revision text, and `updatedAt`. Use that result for the no-op, the pre-SET recheck, recovery, and the post-publication recheck. Keep `receipt`, `authenticate`, `observe`, and `verified` acknowledgement-only and limited to signed Backlog. State that the raw result cannot clear a pending Core action.

The trunk pin `015952247f60df364ec27e60d2c59425c1088642`, the preserved `Live.prepare_send` hold, ledger tip `5304e95b51a161a103947ea1e9456f2754accb1c`, child `3e507f8bf7538b3b36c03f04513341c77f543fb7`, event `5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8`, one SET, the restart proof, and leaving #1402 open match the design and baseline. No implementation is required to close this document round.