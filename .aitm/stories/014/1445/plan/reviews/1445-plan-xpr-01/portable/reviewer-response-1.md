---
story: 1445
level: "xpr"
artifact_path: ".aitm/stories/014/1445/plan/updates.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1445-plan-xpr-01"
artifact_digest: "sha256:e551e166bf0a3c24fced03bc9d4ad309f12689afbc36e738bd3fcc81cd488ccb"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

- Kind: implementation plan
- Digest: `e551e166bf0a3c24fced03bc9d4ad309f12689afbc36e738bd3fcc81cd488ccb`
- Reviewer: Grok 4.7 High, independent
- Author and responder: Codex
- Round: 1
- Open findings: none

The plan matches the bound design. Production edits stay in `packages/aitm-core/src/aitm_core/migration/v0.py`. The generic recorded-type set stays unchanged. After `_normalize` succeeds and before the opaque fallback, a pure predicate may admit only `core.story.updated` through the existing known-event path once. The tuple requires path, physical line, file and envelope story affinity, raw SHA-256, and a whole-envelope SHA-256 over sorted compact JSON, UTF-8, ASCII escapes, with nonfinite values rejected and serialization failure failing closed. Inventory, apply, declarations, and CLI behavior stay unchanged. Apply and cutover stay forbidden.

Pin arithmetic holds. Observation `1ceffa1bd` is 9,801 records, 9,788 mapped, 13 opaque, with ten `unsupported-required-legacy-event` cutover blockers and 52 issuance holds. Admitting these ten yields 9,798 mapped and the three `#1158` opaque witnesses. The supplied refresh `2af5e83` is 9,811 mapped of 9,824, with the same ten paths, lines, and raw hashes, so 9,821 mapped is the same delta. Both tips keep those three witnesses, 52 issuance holds, and zero remote effects. Any other change in sequences, story projections, links, parentage, aliases, reservations, or blockers stops the work.

Negative controls cover the design threats: a malformed estimate on a valid envelope, an unknown core type, changed provenance, an extra priority field, changed raw whitespace, a copy at a new line that must neither consume nor duplicate the original, and a stale raw digest with altered parsed data. Invalid envelopes remain on the existing validation boundary. Unit fixtures use the MemoryReader pattern, preserve line endings and positions, and stay free of live Git and network. Deriving envelope fingerprints during implementation is the correct document-stage boundary.

Delivery matches the story gates: declared-manual Grok 4.7 High XPR of the exact design, of this plan, and later of the PR head; native admission; an isolated, network-denied comparison; closure of `#1445` only; stop at four agent-hours, on ambiguity, or on scope expansion.