# Independent implementation-plan review for #468

Date: 2026-12-04. Reviewer: separate Codex reviewer, read-only.

Initial disposition: changes requested.

1. Verify native metadata and exact adapter/store compatibility before implementing recovery. The bundled CLI version does not by itself establish the native format.
2. Specify exact private reference ingress, ordinary same-chat recovery triggers, and how caller-assigned forwarded attempt identities survive restart.
3. Validate idle writer authority early. Test authorized cohort filtering, concurrent helpers, publication crash recovery and no-op replay.

The revised plan incorporates the observed current Desktop metadata, adds a narrow format qualification task, names ordinary recovery entry points and exact references, and requires a non-mutating diagnostic of the authorized writer handoff. The closeout task now bounds publication separately from capture, filters by authorized attempts and tests restart after the remote accepts a write.

Re-review: **Pass for owner review.** The reviewer confirmed the three items are resolved and found no outstanding actionable issues. Genuine ordinary-chat idle final-turn publication, protected readback and no-op replay remain delivery gates.

Reviewed plan SHA-256: `36fcbf563a079f77a8f6f24b5d93b50769e41b88269f666338a08368721b9d61`.

The registered peer-review CLI returned `APR_PRIMARY_AUTHORITY_UNAVAILABLE` in this clone. This review was conducted through a separate reviewer agent.
