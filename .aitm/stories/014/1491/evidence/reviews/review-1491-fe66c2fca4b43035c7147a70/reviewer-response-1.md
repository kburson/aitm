---
story: 1491
level: "xpr"
artifact_path: ".aitm/stories/014/1491/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-28T20:03:53Z"
artifact_digest: "sha256:1d4891b61e165b81458d0f98c74928af8c5f9fa94167ccf35ac4ed0396626f0c"
finding_ids: ["F1", "F2"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Target SHA256: `1d4891b61e165b81458d0f98c74928af8c5f9fa94167ccf35ac4ed0396626f0c`

Scope matches the owner decision: `--details` only on `--check` of one issue, read-only, legacy writer left disabled, no invented baseline, no other features or dependencies, one child, accepted only after that child’s tests, reviewed PR, CI, merge, and published AITM delivery.

**F1 (correctness).** The opening rule requires the prerequisites a sync would add and remove. That delta exists only for legacy sync, which reconciles planning and GitHub with a baseline. Migrated records use JSON frontmatter, have no baseline, and the legacy writer stays disabled, so the real repository has no sync delta. The design then only “offers” a comparison and does not define the two sets. Make `--check ISSUE --details` mandatory for migrated records, with additions = recorded blocked-by numbers absent from current GitHub prerequisites, and removals = current GitHub prerequisites absent from the recorded blocked-by list. Identify this output as a planning-versus-GitHub comparison. Keep the existing comparison for supported legacy inputs. Do not enable the legacy writer or synthesize a baseline.

**F2 (testability).** “Clearly labeled as a comparison against planning” has no oracle. Require one exact phrase or structured field, emitted on the migrated path, so a test can reject output that looks like a legacy sync diff for a JSON-frontmatter record.

**Advice**

- Invalid `--details` uses the existing usage-error status and stops before sync or comparison. Valid `--check ISSUE --details` keeps the exit status of `--check ISSUE`.
- Always print both groups. Pin the empty-group token. Sort by integer issue number. Leave unchanged numbers out of both groups.
- On lookup or GitHub failure, keep existing `--check` behavior and write nothing.
