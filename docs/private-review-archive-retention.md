# November 26, 2026 review archive retention

The November 26 backup captured review inputs, results, and experiment
checkouts. This index points to the durable planning records and identifies
evidence recovered during the December 4 retention review.

## Receipt-linked review records

All 12 archived files indexed by the restore verification matched the
SHA-256 values recorded in planning. Public Git holds the review decisions
and supporting technical evidence listed here.

| Story | Planning receipt | Review evidence |
| --- | --- | --- |
| #119 | [Qualified source review receipt](../.aitm/stories/001/119/plan/qualified-source-review-status.json) | [Round 1](../.aitm/stories/001/119/plan/qualified-source-review-r1.md), [round 2](../.aitm/stories/001/119/plan/qualified-source-review-r2.md), [round 3](../.aitm/stories/001/119/plan/qualified-source-review-r3.md) |
| #121 | [Coordinator JIT round 2 receipt](../.aitm/stories/001/121/plan/coordinator-independent-jit-r2-receipt.json) | [Round 2 verdict](../.aitm/stories/001/121/plan/coordinator-independent-jit-r2.md), [reviewed code](https://github.com/kburson/aitm/tree/755fa2ece56cfa8c70a460b269d947ec6e958b2f), [planning evidence snapshot](https://github.com/kburson/aitm/tree/dcee3efeda7c17a80dd28f73c07a9aab49afe5fb) |
| #282 | [Claude telemetry review receipt](../.aitm/stories/001/282/plan/claude-otel-independent-receipt.json) | [Round 1](../.aitm/stories/001/282/plan/claude-otel-independent-r1.md), [round 2](../.aitm/stories/001/282/plan/claude-otel-independent-r2.md), [reproduction](../.aitm/stories/001/282/plan/claude-otel-reproduction.md) |
| #295 | [Claude evidence design digests](../.aitm/stories/002/295/design/claude-evidence-design-review-digests.sha256) | [Round 1](../.aitm/stories/002/295/design/claude-evidence-design-independent-r1.md), [round 2](../.aitm/stories/002/295/design/claude-evidence-design-independent-r2.md), [reviewed design](../.aitm/stories/002/295/design/2026-11-14-295-claude-evidence-design-r2.md) |

The receipts preserve the original digest links. The public records preserve
the technical findings and decisions. The raw prompts, response envelopes,
and project-board snapshots were part of the original byte-for-byte backup.

## Benchmark and experiment environments

The [#290 benchmark readout](../.aitm/stories/002/290/plan/benchmark-readout.json),
[independent review](../.aitm/stories/002/290/plan/benchmark-review.md), and
[reproduction guide](../.aitm/stories/002/290/plan/reproduce.md) preserve the
APFS benchmark results and the source and workload needed to reproduce them.
The dedicated APFS image was used as temporary test storage.

The large evidence bundles for [#290](../.aitm/stories/002/290/story.md),
[#293](../.aitm/stories/002/293/story.md), [#323](../.aitm/stories/003/323/story.md),
[#337](../.aitm/stories/003/337/story.md), and [#339](../.aitm/stories/003/339/story.md)
already have exact SHA-256 matches in their planning records. The copy of
each bundle from the November backup adds no evidence.

## Recovered data

[Historical Python coverage observations](private-review-archive-data/archived-python-coverage-observations.json)
preserve aggregate and per-file counts from 22 original reports as eight
distinct profiles. The export also preserves the #303 policy denominator.
Each observation records its original SHA-256 and the hash of its normalized
profile. The linked qualification records identify the accepted gates.

[Coverage lines and branch arcs](private-review-archive-data/archived-python-coverage-lines-and-branches.json)
preserve the underlying executed, excluded, and missing line vectors and
the branch arcs. The profile keys match the coverage counts.

The [story review index](../.aitm/review-index.md#review-folders) links to
recovered token counts for 34 responses across 14 stories. Each response
matches a digest in a planning receipt. These observations provide partial
evidence and can overlap existing story Actuals. The
[original combined export](https://github.com/kburson/aitm/blob/6a1fe010146f2bac1da671c39bace1ea3cb79441/docs/peer-reviews/archive-retention-data/archived-review-token-counts.json) is preserved in Git history.

## Experiment Git history

The [Git tip audit](private-review-archive-data/review-archive-git-tip-audit.json)
records the disposition of all 50 tips that were missing from the local
object database. Their restored object closure contained 12,975 reachable
objects and passed an offline check for missing objects.

The production monitor changes from #210 are represented by the
[delivered implementation](https://github.com/kburson/aitm/commit/ede095d8ce46d6d1dc5138a849259cfc74e34787).
The [native desktop capture record](../.aitm/stories/001/210/plan/2026-11-12-210-native-desktop-capture.md)
preserves the findings from the private capture. The #293 variants were
fault fixtures derived from the [public benchmark baseline](https://github.com/kburson/aitm/commit/75d4bc06657f93f77d6b07e3ae2605cb1c9a269f).
The [qualification summary](../.aitm/stories/002/293/plan/qualification-summary.json)
and committed evidence preserve the experiment, assigned workload, and
case matrix. The [#323 recovery recipe](../.aitm/stories/003/323/plan/recipe/)
and rehearsal evidence preserve the missed-slot recovery procedure and its
results. Two archive pointers identify the same public
[upstream Codex release tree](https://github.com/openai/codex/commit/c40729ea5cf8e947481b130c59807273eda2f8e9).

The retention review also examined 218 files from the original audit and
105 additional standalone review, decision, and closure records. The
datasets above preserve the additional technical and accounting data
identified in those files.
