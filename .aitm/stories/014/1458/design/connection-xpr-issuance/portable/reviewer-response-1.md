---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/design/connection.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-27T01:10:26Z"
artifact_digest: "sha256:7ba17c83de1e1030f3fe972090beb5b193d5d31df54924c7e2a6487e53cb620c"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Artifact `7ba17c83de1e1030f3fe972090beb5b193d5d31df54924c7e2a6487e53cb620c`.

Findings: none.

The first-issuance addition holds under the accepted local safety conditions. Core still creates the reservation, random operation id, and generation-one dispatch token after start. This launcher alone uses a versioned marker fixed before Core runs, derived from the configured destination, issuer kind, full approved intent with its preselected approval id, and the semantic key. Existing issuer equality may differ only in Core's operation id. The owner-signed permit still covers the exact HTTP method, path, and body through installed RFC 8785 SHA-256. Before dispatch or observation, the independent verifier attests the published current reservation, generation-one token, approved marker, and unchanged eligible source. The writer signs neither that binding nor the permit. The journal retains the binding, and recovery requires the same digest, claim, marker, and approval id. Missing proof fails closed and may leave the published Core claim unresolved. Recovery stays observe-only. Historical reservations stay on their existing path. Default payloads remain in force for every other issuer.

Writer reads stay limited to `GET repos/{configured repository}` with an empty body and `POST graphql` of the installed `_SCHEMA` with only the selected project variable. Both require active primary authority and leave any mutation reference untouched. Issue-option and prior-value reads stay on observe. `snapshot` and `issue_options` call `Route.read`, so a successful post-consume check leaves the reference armed. `Route._send` disarms unused references. Only the validated primary mutation exchange spends one. A failed check drops that invocation reference and preserves the committed claim. Direct exchange still requires the committed row, current schedule, actor, destination, permit, key, request digest, authority, and suppression. The bot remains the independent observer.

This decision covers the local design and plan text only, inside the 19-hour connection bound. Qualification and hosted effects stay outside this stage.

1458