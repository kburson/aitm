[21:44:01]
**FAIL.** The scope is right, but the plan can't be accepted against C02/C03 as written. It promises outcomes that the readiness evidence says the fixed wheel can't deliver, and it leaves several C03 proofs unnamed.

**Blocking criteria**

1. **Task 1 contradicts the known gap.**
   - The readiness note says Core's epic receipt reader omits all 56 Partial observations and the pinned dashboard holds superseding revisions as unsupported.
   - "Preserve Partial historical timing through that path" and the fixture tests for split, alias and correction can't both pass on the real archive with the fixed wheel and reader.
   - Predeclare the outcomes. Either the pinned reader accepts the revisions and the cases pass, or it holds them and C02 is recorded as Not satisfied, with the candidate and new wheel evidence that would be needed.
   - Fixture success must not be reported as real-archive success.
   - State separately what the real archive proves (digests, parent binding, old-pin equality) and what only the fixture proves.

2. **C02 checks are missing or implicit.** Name an expected result for each:
   - Timing adoption succeeds with usage absent or unverified, and legacy usage is kept as opaque evidence.
   - Overlap without identity linkage is held.
   - A verified alias is canonicalized exactly once.
   - Identical replay is a no-op.
   - A conflicting or incomplete publication is held, and prior published views stay unchanged.
   - Partial evidence is not promoted to Actual.
   - Fresh-clone and index equality hold (C51).
   - Interruption is tested on both sides of a multi-story publication.
   - Production apply stays blocked without an exact declaration and authority.

3. **Task 2 is too vague for C03.** "Separate controls" needs an explicit case list with expected milliseconds and a separate control for each:
   - Concurrent distinct actors add.
   - Same-actor duplicates union.
   - Scope switches and review handoffs partition time.
   - Tool intervals inside a turn count once.
   - Owner wait, idle and unattended work add zero Actual.
   - Unsupported sources or missing boundaries give Partial or Unknown.
   - Epic elapsed comes from the epic's own kickoff and verified finish, and descendant boundaries don't substitute.
   - The Core trip clock stays independent.
   - Required native cases: an open owner request, a completed wait, separate all-phase and implementation boundaries, and a concurrent agent.

4. **Native provider admission isn't addressed.** The harness excludes tool-only rows and can't establish provider admission. Require provider proof from real native evidence, not only the fixture harness. Compare a fresh reader with the original on one pinned native report, and recompute the shared C01 cases. List the five registered timing sources by name and digest.

5. **Claimed coverage must be narrowed.** C03 requires qualification on each claimed client or host. "Only the evidenced Codex historical scope" is acceptable only if #229's claim is explicitly reduced to that scope, with every other client or host Unknown. Give a coverage table with a Full, Partial or Unknown status for every metric.

6. **Task 3 closure needs a sequence.**
   - Retain the owner approval (December 13, #72 wheel only) in a durable record that all three issues cite.
   - Run the independent review before any closure, and have the reviewer be someone other than the author.
   - Close #2, #228 and #229 only after every finding is resolved and both children are accepted.
   - A Not satisfied outcome under criterion 1 or 5 means the issues stay open or are re-scoped. They are not closed with a caveat.

7. **Fixed-artifact guards.**
   - Assert in every run that the installed wheel hash is 83e7037f… and that the reader pin is bc8063b….
   - Don't use later trunk code such as #1168.
   - Record the qualification commit separately, as the plan intends.
   - Keep the Agent Cost as Unknown, with no Actual published or board projection made.

**Needed for PASS:** revise the plan to cover items 1–7 with explicit expected outcomes. Then I'll re-review.
