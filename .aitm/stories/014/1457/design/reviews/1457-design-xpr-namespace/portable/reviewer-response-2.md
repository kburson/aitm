---
story: 1457
level: "xpr"
artifact_path: ".aitm/stories/014/1457/design/namespace.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1457-design-xpr-namespace"
artifact_digest: "sha256:342ac464be1888a058f8ddb7cabc3188de8b4be500589b72031c033dad8752d6"
finding_ids: []
---
## Decision

accepted

## Original response

ACCEPT

SHA256 342ac464be1888a058f8ddb7cabc3188de8b4be500589b72031c033dad8752d6

Open IDs: none

NS-1 is met. The addendum replaces the one decimal comparison in `verified` for a single case: the stored issuer equals the active installation issuer, backlog is GitHub, the binding repository matches, and the namespace is the byte-exact `github:` prefix joined to that same owner/name, with no normalization. Every other case, including an absent issuer, keeps decimal equality. There is no caller bypass. Current publication, strict binding, expiry, signature, revision, and readback stay mandatory.

NS-2 is met. The declaration is the existing authenticated acknowledgement and its Grant, which already carries the numeric repository ID and the published binding. The configured reader authenticates only after fresh GraphQL `nameWithOwner` and `databaseId` match that pair. Failure stays pending. The text adds no reader method, port, schema, credential, or name-to-ID conversion. Core continues to trust the supplied reader under the current contract.

The adapter remains limited to the original Backlog publication, installed pins, signed ordered membership and Status requests, native revision in place of the pilot Owner column, provider-version change as a same-value rewrite, and no writer callback or recovery mutation. That stays inside the recognition rule. No further capability, budget, or contract change is authorized. This review is of the document only and claims no implementation proof.