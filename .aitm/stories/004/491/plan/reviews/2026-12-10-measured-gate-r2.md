# Independent measured gate and C52 pickup review, round 2

Claude session `ace98e90-9e69-4b3c-8458-600f34beac2b`. The scope re-review passed. The transition plan required a repeat protocol and disposition.

# Independent re-review of `ecf1634de` (#491): AMP authority and #68 plan shape

I read the files you named and made no edits. I couldn't read GitHub, so no issue edges were verified. I also didn't confirm that `dd6999d` or tree `09eadf5` exist. I read "AMP" as the approved measured-performance amendment, meaning the approved read-gate note.

## Verdicts

| Area | Verdict |
|---|---|
| AMP authority and active scope/edges | **PASS** for authority and the local records. The GitHub edge readback stays open, and there are three follow-ups below. |
| #68 plan shape (excluding future frozen ceilings) | **FAIL, narrow.** Only the one-second transition clause needs fixing. The rest passes. |

## 1. AMP authority and active scope/edges: PASS

**Authority**
- The note (`2026-12-10-approved-measured-read-gate.md:3,5,7`) supersedes only the read threshold, the #1146 ordering and the #71 sibling set. It also names the warm-read bullet in core-design Performance budgets and the C52 `<150ms` clause. That closes r1 item 7.
- It keeps the entrypoint-timing and lazy-loading rules and every other gate. It states "No release is authorized by this change", and #72 keeps separate authority for version, source and artifact hash.
- The options note (`release-scope-options.md:5`) delegates the milliseconds to the coordinator, subject to independent review. Pickup line 5 provides that review.

**Edges, read from the local records**
- #68 `blocked-by` is [23, 56, 59, 60, 61, 62, 65, 66, 67], so #1146 is gone (`68/story.md:11`).
- #491 `children` is [68–72] (`491/story.md:9`), and the delivery plan matches.
- #71 admits #68, #69 and #70 (`71/story.md:36,110`).
- #1146 has `blocking: []` and is still open, with the measurements linked (`1146/story.md:9-11,38`).
- `measured-gate-native.json` agrees: no `read_optimization_blocks`, required siblings 68, 69 and 70, and no holds.
- Every r1 local correction (1–7) is applied.

**Follow-ups (none touch authority)**
1. **GitHub readback is unproven.** `measured-gate-native.json` is a local projection with no source or timestamp fields. Read back the three edge removals on GitHub before commissioning #68.
2. **Superseded records aren't marked.** Only three files mention supersession or the new note (the pickup, the delivery plan and the note itself). Four records are unmarked:
   - `performance-amendment-native.json` still lists #1146 as a child and a #68 predecessor, with a 20.5 h forecast.
   - `performance-replan-disposition.md:13` calls the 20.5 h forecast "active".
   - `read-path-replan.md` and the replan draft still require 150 ms.
   - `1146/story.md:30` labels the superseded draft "Approved amendment".
3. **The #68 estimate is inconsistent.** `68/story.md` frontmatter and line 32 say 3 h, line 108 and the pickup say 3.5 h, and the #491 child list says "#68 · 3 h". The 3.5 h figure would make the child sum 16.0 against the stated 15.5 h. The note defers the forecast reassessment to #68 pickup, so this is fine for now. Fix it at that reassessment.

## 2. #68 plan shape: FAIL, narrow

**What passes.** All r1 pickup items are now present:
- the ceiling rule (`c52-pickup.md:5`), with exclusive "next 100 ms above 125%"
- a median of five full-process runs, with every sample and over-limit sample retained
- a reviewed fresh baseline as the only way to reassess a miss
- independent review of the frozen ceilings and fixture before Develop
- the refused bound Dev-to-Review `explain` with its two unknown guards, and backlog `explain` as supplemental
- the test-only xdist lane, the eight-worker 10 s lane, the inventory check, and the `measure_entrypoint` seam
- `core-performance.md`, plus the receipt and closure items

**What fails: the 1-second local transition (line 6).** The one-second limit is preserved in the note (line 5), the delivery plan (line 7) and the pickup. The clause is still too weak for what you described:
- **No repeat protocol.** Reads get five runs and a declared statistic. The transition gets neither, so one sample can't settle it either way.
- **Ambiguous disposition.** "Treat an observed budget failure as a disposition and preserve it" can be read as accept-and-record. `68/story.md:70` says a failed budget becomes a bounded replan, never hidden scope.
- **The over-one-second sample is recorded nowhere I read.** `baseline.md:15` says the transition is "unmeasured here", and the baseline JSON has no transition data.

**Suggested edit to line 6, preserving your intent:**
- The 1 s limit is fixed and unchanged. Do not derive it with the read-ceiling rule.
- Record the initial two-span exceedance as an unresolved observation, not a result.
- Declare the repeat count and statistic before the repeat runs, and retain every sample.
- A miss goes to bounded replan under `68/story.md:70`. It is not relaxed, waived or treated as release approval.

**The statistic is an open decision.** The core design says only "<1s". Using median-of-5, as for reads, would be a judgment call. It needs an explicit owner or reviewer decision, not a silent choice.

**Minor:** pickup line 7's "existing limits of five under-10-second runs and median at or below 9 seconds" trace back to `performance-replan-draft.md:19` and the r2 review, not the active note. Restate them in the note or link the source.
