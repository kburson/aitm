---
story: 1448
level: "xpr"
artifact_path: ".aitm/stories/014/1448/design/reader.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1448-design-xpr-01"
artifact_digest: "sha256:f335068941e613f8e365f9c7fb8ed28de3a1cd09b9a3419955e0afb51a841ff8"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Kind: design. Digest: `f335068941e613f8e365f9c7fb8ed28de3a1cd09b9a3419955e0afb51a841ff8`.

Round 1 of the supplied #1448 design. Material findings remain open. This round asks for design-text fixes only.

### F1 — Installed success coupling
Installed `verified` keeps the action pending unless `str(grant.repository) == binding.namespace`. `grant.repository` is the numeric repository id. `binding.repository` is the repository name. `binding.namespace` is the numbering namespace. The design pins the name and the numeric id, and it checks repository and namespace against scope and grant. It must also require the approved grant and the published binding to satisfy that decimal equality. Whole-binding equality alone does not. A Core change is out of scope, so the fixture has to meet the installed check or the success proof cannot clear the pending action.

### F2 — Separate the two digests
The final Owner revision and the acknowledgement request digest use different `digest` inputs. `Projection.stages`, with the bound publication, empty prior, Status Backlog, and the pinned option, sets the final Owner text from the publication dump, the action dump, the item, and the edits. The isolated replay sets `request_digest` from `digest` of the four ordered payload objects: Admit, then the three SETs, in row order. State those inputs separately. `Acknowledgement.revision` must equal the final Owner text. `request_digest` must equal the payload digest. Keep both as comparison data.

### F3 — Proof results
Name the story’s required results. Substituted item, stale revision, missing receipt, incomplete response, and writer self-attestation each leave the exact pending action. One current match removes it. Invalidating one fact that was accepted makes it pending again. Record zero reader writes and an unchanged publication tip. On success, return one `Observation` whose grant is the validated grant, whose `complete` is true, and whose `revision` equals that Owner text. Use the disconnected synthetic fixture only.

Open findings: F1, F2, F3. None closed. Acceptance waits until all three are resolved in the design.