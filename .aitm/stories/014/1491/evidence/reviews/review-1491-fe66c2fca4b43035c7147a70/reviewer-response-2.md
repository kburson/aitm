---
story: 1491
level: "xpr"
artifact_path: ".aitm/stories/014/1491/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-28T20:07:03Z"
artifact_digest: "sha256:1d0b4130a4ad93a87acab4260a36d3fb0db9a8afd14ba0347160405b2c8c6ac1"
finding_ids: ["F1"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Target SHA256: `1d0b4130a4ad93a87acab4260a36d3fb0db9a8afd14ba0347160405b2c8c6ac1`

Scope matches the owner decision. `--details` is only the read-only, single-issue preview. Legacy writers stay disabled, no baseline is invented, and acceptance is still one child after tests, reviewed PR, CI, merge, and published AITM delivery.

The exact label `GitHub compared with planning`, the legacy sync delta, and the `Add` / `Remove` / `(none)` format are defined.

**F1 (correctness and testability).** The migrated path still does not define one pair of sets, so a test has no single oracle. "Recorded blocked-by numbers missing from GitHub" leaves a recorded blocked-by number that exists on GitHub, but is absent from the selected issue's current prerequisites, out of Additions. "GitHub prerequisites missing from planning" can keep a current GitHub prerequisite that the story mentions outside its recorded blocked-by list out of Removals. For `aitm.story/v1`, additions are recorded blocked-by numbers absent from that issue's current GitHub prerequisites. Removals are that issue's current GitHub prerequisites absent from its recorded blocked-by numbers. Keep the label, the legacy-input sync delta, disabled legacy writers, and no invented baseline.

**Advice**

- On issue lookup or GitHub failure, keep the existing `--check` exit status and print no label and no groups. Print both groups only after both sets load.
- Reject every other `--details` use with the existing usage-error status. A valid `--check` of one issue with `--details` keeps that `--check` exit status.
- For `aitm.story/v1` success, print exactly three lines: `GitHub compared with planning`, then `Add: …`, then `Remove: …`. Separate two or more numbers with `, `. Emit that label only on this path.
