---
story: 1493
level: "xpr"
artifact_path: ".aitm/stories/014/1493/plan/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "plan"
submitted_at: "2026-12-28T20:40:25Z"
artifact_digest: "sha256:918b6b5a80c5624ac8be4aa54b64ab081af37a70813af5db8ebb3dd338206635"
finding_ids: ["F1", "F2"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Target SHA-256: `918b6b5a80c5624ac8be4aa54b64ab081af37a70813af5db8ebb3dd338206635`

The plan is the story 1493 plan record. The product scope is right: one issue, `--check --details single ISSUE`, read-only, same default output, same sync logic, legacy writers left disabled.

### Blocking

**F1. Legacy and migrated oracles are collapsed.** The checklist tells legacy input to report the existing sync’s planned GitHub additions and removals, then defines additions as recorded blocked-by numbers missing from GitHub and removals as GitHub prerequisites missing from planning. Legacy sync reconciles with a baseline, so its planned set is a different oracle. `aitm.story/v1` records have no baseline: that path must compare directly, print `GitHub compared with planning`, and must not invent a baseline or present a sync prediction. Acceptance criterion 4 assigns the set difference to migrated output. Criterion 5 tests both formats for the same result shapes and never requires legacy numbers to match the current planner for that issue. Scope the set arithmetic to `aitm.story/v1`. Add criteria: legacy Add/Remove for the selected issue equal the existing planner’s prerequisite changes for that issue; migrated Add is planning blocked-by minus GitHub prerequisites, Remove is the converse; migrated mode creates no baseline.

**F2. Ignore was replaced by reject.** The preview must ignore every other issue and every other field, and it must omit unchanged numbers and unrelated edges. The plan drops that rule and tells the implementer to reject foreign dependencies. Rejection is a nonzero exit on input that should still print both groups. Acceptance criteria do not separate omitted edges from malformed input. Restore ignore for other issues, other fields, and unrelated edges. Keep the nonzero exit for every other `--details` combination and for malformed or incomplete input, with zero writes, before comparison or sync. Where the current reader already rejects a foreign dependency, keep that rejection as existing behavior.

### Advice

- Put the exact lines `Add: #2, #10` and `Remove: (none)` in the acceptance criteria, including both-empty, each single-sided case, ascending numeric order, and the migrated label on `aitm.story/v1` output.
- Remove `aitm.user.toml` from coverage. Limit the change to the sync tool, its tests, and usage docs.
- Bind the live check to the installed command on one real `aitm.story/v1` issue: exit 0, the required label, both groups, and no mutating GitHub or baseline write. Keep the reviewed PR and passing CI as delivery gates outside the behavioral contract.
- Spy on GitHub mutation methods and baseline creation, including the rejection paths.
