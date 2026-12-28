---
story: 1491
level: "xpr"
artifact_path: ".aitm/stories/014/1491/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 3
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-28T20:11:23Z"
artifact_digest: "sha256:a6d977729edd90e26dd422d24733496145ccb917aada3c5ff4b0922e81f018a4"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Target SHA256: `a6d977729edd90e26dd422d24733496145ccb917aada3c5ff4b0922e81f018a4`

No blocking findings. Scope is the owner’s single-issue read-only Blocked-By preview: one child, no extra features, and acceptance only after that child’s tests, reviewed PR, CI, merge, and published AITM delivery.

The migrated `aitm.story/v1` path has one oracle for the selected issue. P is its recorded blocked-by numbers. G is its current GitHub prerequisite numbers. Add lists P minus G. Remove lists G minus P, under the label `GitHub compared with planning`. Supported legacy input still reports that issue’s existing sync additions and removals. Legacy writers stay disabled, and no baseline is invented.

Both groups are testable: ascending numeric order, `#` numbers joined by `, `, `(none)` when empty, and no unchanged numbers. Every other `--details` combination exits nonzero before comparison or sync. Malformed or incomplete input is rejected with no writes. Existing invocations, default output, exit behavior, and sync logic stay in place.

**Advice** (non-blocking)

- On issue-lookup or GitHub failure, keep the existing `--check` exit status and print no label and no groups. Print both groups only after both sets load.
- Reject every other `--details` use with the existing usage-error status. A valid `--check` of one issue with `--details` keeps that `--check` exit status.
- For `aitm.story/v1` success, print exactly three lines: `GitHub compared with planning`, then `Add: …`, then `Remove: …`. Emit that label only on this path.
