---
story: 1448
level: "xpr"
artifact_path: ".aitm/stories/014/1448/design/reader.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1448-design-xpr-01"
artifact_digest: "sha256:cc6f1b2da4efc322b2220ddf3a32d97baad1df76ca73b98d7a6f0b11c6f8aede"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Kind: design. Digest: `cc6f1b2da4efc322b2220ddf3a32d97baad1df76ca73b98d7a6f0b11c6f8aede`.

Round 2 of the supplied #1448 design. The exact acceptance rules close the round 1 findings. No new material correctness, scope, or evidence issue remains. No implementation is required in this document round.

F1 is closed. The approved grant and published binding must satisfy `str(grant.repository) == binding.namespace == str(scope.repository_id)`, with the binding repository as the pinned `owner/name` and no alternate decimal spellings. That is the installed `verified` coupling, and it stays inside the fixture.

F2 is closed. The final Owner text is the `Projection.stages` digest of the publication dump, action dump, item ID, and the single Status and pinned Backlog option edit. `Acknowledgement.revision` and the live Owner text both equal that value. Separately, `request_digest` is the digest of the four ordered payload objects, queries and variables included: Admit, SET pending Owner, SET Status, then SET final Owner. Those payloads stay comparison data.

F3 is closed. Substituted item, stale revision, missing receipt, incomplete response, and writer self-attestation each leave exactly `project-backlog:<operation>` pending. One current match returns `Observation` with the validated grant, `complete` true, and revision equal to the final Owner text, and that pending action is removed. Invalidating a previously accepted fact makes that same action pending again. The disconnected proof records zero reader writes and an unchanged publication tip.

Scope remains one opt-in reader, a disconnected populated fixture, and installed Core behavior. Empty metadata and the writer helper still cannot acknowledge. No Core, writer, issuer, credential, permission, registration, lifecycle, hosted read, or #1402 completion is added.

Open findings: none.