# Independent measured gate and C52 pickup review, round 1

Claude session `bd752f51-a1af-445e-8d8b-d6724519bef8`. Plan and native projections were reconciled after this review.

## Review result

**Accepted scope reconciliation: FAIL on the exact records, though the owner decision itself is sound. I'd put it on hold until the corrections below are applied.** I read the approved note, the baseline JSON, the pickup, the scope-options and disposition notes, core-design `Performance budgets` (line 656), and the live #68, #71, #491 and #1146 story files. I checked these files only. I could not read GitHub issue edges, and I had no shell to run git, so I could not confirm that the `dd6999d`/`09eadf5` commit and tree exist as pinned.

**Applicable C52 JIT: FAIL, hold for corrections.** Nothing in the C52 pickup contradicts the amendment. It is incomplete, though, so it can't yet serve as the JIT basis.

The numerical sample validation is separate, as you asked.

### What holds up
- The approved note is internally consistent. It keeps the other gates:
  - transition under 1 s
  - eight-worker suite under 10 s
  - exact inventory
  - protected CI
  - post-release proof
  - the 400-sync workload
- The note says the amendment supersedes the earlier EP22 amendment only for the read threshold, #1146 ordering and the #71 sibling set. It also authorizes no release.
- #72 keeps its separate authority for version, source and artifact hash.
- The baseline JSON matches the note's claims:
  - Head is `dd6999d`.
  - There are nine samples per command on local fixtures and seven on shared ones.
  - Shared `explain` is not timed.
  - It states its own limitation: "evidence of present latency, not stable upper-tail thresholds".
- If the ceiling rule is applied to this single session, it gives 700 ms for local `show`, 700 ms for local `list`, and 1,800 ms for bound-dev `explain`. These are indicative only, because the pickup correctly requires at least two sessions.

### Scope reconciliation: exact corrections
The approved note is untracked, and none of the live records have been updated to match it. They still carry the superseded #1146 scope.

1. **`.aitm/stories/000/68/story.md:11`**: remove `1146` from `blocked-by`.
2. **`.aitm/stories/000/68/story.md:108`**: replace "#1146 must deliver before pickup" and the 3.5 h wording. Point to the approved note and say the read gate is a measured per-command limit. Also add a pointer that the `<150ms` text in the historical Test-first block (line 66) is superseded for acceptance.
3. **`.aitm/stories/000/71/story.md:110`**: change "all four sibling deliveries #1146, #68, #69 and #70" to the three siblings #68, #69 and #70.
4. **`.aitm/stories/004/491/story.md:9`**: remove `1146` from `children`. Line 58 says #1146 is a predecessor and fourth sibling at 20.5 h, so replace it with the approved-note pointer. Mark the 20.5 h figure as "reassess after #68 pickup, less 4 h of #1146".
5. **`.aitm/stories/011/1146/story.md:10`**: remove #68 from `blocking`. Keep #1146 open and link it to its measurements and the original optimization context, as the note says.
6. **`.aitm/stories/004/491/plan/2026-12-10-delivery.md`**: lines 15 and 19–25 still say #1146 is ahead of #68 and that "source admission remains held on #1146" because the 150 ms gate is unmet. Rewrite both to the approved gate.
7. **Parent design `core-design.md:658` still says "under 150 ms".** The note calls the design immutable at its pinned publication, but it never names that bullet as the amended acceptance criterion. Add one explicit sentence to the approved note, for example: "supersedes the core-design Performance budgets read bullet and the C52 `<150ms` test-first clause for EP22 acceptance only; the 'measure the complete entrypoint, do not subtract startup' and lazy-loading rules are retained". Otherwise the accepted design and the acceptance contradict each other.
8. **GitHub edges** (not verifiable here): remove #1146 as a predecessor of #68, as a child of #491, and from #71's sibling set. Read back each change before treating the records as applied.

### C52 JIT: exact corrections
The pickup (`2026-12-10-c52-pickup.md`) leaves out several controls from the approved note.

- **Ceiling rule not stated.** Add the rule: about 25% above the largest relevant observed sample, rounded up to the next 100 ms.
- **Pass criterion not stated.** Add that the median of repeated full-process candidate invocations is compared to the limit, with the repeat count declared and all individual samples and over-limit observations retained. Line 5 says only "verify each returned row".
- **No failure disposition for reads.** Add "adjust only through a reviewed fresh baseline, never from a failed candidate alone". Line 6 has a failure disposition for the local transition only.
- **No frozen-limits review step.** The approved note says "Review the frozen timings and exact fixture in #68's pickup". The pickup has no review step, so add an independent review of the frozen ceilings and fixture before Develop.
- **Fixture caveat.** The baseline's bound-dev `explain` ended `refused` with two `unknown` guards. The pickup requires "expected guard evidence", and the design forbids suppressing unknown or pending information. State the expected outcome and guard statuses for the enforcing fixture, so the check can't pass trivially. The enforced-fixture list should also say that local backlog `explain` is supplemental, as the approved note does.
- **Estimate.** The 3.5 h figure should be re-stated against the amended scope. Also state whether the measured-limit freezing (at least two sessions) fits inside it.

### Hold
Do not commission #68 Develop or the C52 JIT until corrections 1–7 and the pickup edits are applied and committed, and the GitHub edges are read back. The two untracked plan files should be committed with them. After that, I expect both items to pass on re-review without changing the owner decision.

I made no edits.
