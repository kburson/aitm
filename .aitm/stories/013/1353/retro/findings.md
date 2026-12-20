# #1353 · Evidence-only attachment rehearsal for #1239

**A separate local attachment was feasible for supporting evidence. Hold automated delivery credit.** An external research script resolved the existing issue and planning history, ran a check via the installed effort recorder and wrote one private SQLite attachment. There was no new Core story, graduation, transition, delivery or migration. Core has no new command from this spike.

## Read-only inputs

Private installation built from f4c112179b6a5473460eebf70ea1cb101ddcd45f. Planning 60ba2d8dddd2290a4b472a50314db59cd745192c. Three reads of GitHub, Project 24 and remote branch heads resolved consistently through local Git objects. No live writes outside research tracking. Tests used copies, isolated Git objects and unreferenced commits.

Strict matching failed on two real inputs.

- The first parent history check rejected a #1 draft-created event with a null story. The fixture allowed the exact historical line by digest and continued to pin the entire history. No event was repaired.
- GitHub prose still showed rank 140.6. It matched the earlier planning body before e4735d204. The current planning body and Project 24 both showed 330. A comparison allowing that single rank substitution matched the remaining text including acceptance, ignoring trailing whitespace. Keep both original hashes. Changing even the stale rank after attachment requires revalidation. These are explicit research exceptions for this case, not general adoption rules.

## Rehearsal

1. Resolve the known repository and issue IDs, number, URL, open state, title, policy UUID, Project 24 status and rank. Require the expected planning path, v0 identities, parent #1 and both directions of #1239 blocking #1240. Pin all six story and event files, issue body and update time, board values, code revision and tree. Save the planning base for ancestry checks. This fixed fixture does not discover arbitrary aliases elsewhere in the backlog.
2. Use a fresh cycle and private database with installed aitm-effort delivery. Enroll, enter a synthetic phase, run the resolver against the first snapshot with the pin digest as source, end the synthetic measurement, save checkpoint and export. Verification reported five events, managed capture verified and external qualification unverified. The run checked identity only. It did not execute any #1239 acceptance work.
3. Re-resolve the second snapshot. Validate the bundle, operation, source pin and exit outcome. Insert once per repository, issue ID, project, cycle and operation in an immediate SQLite transaction. Include the inputs, captured bundle digest, checkpoint digest and original planning base. Require equality on replay. A separate process with the third read replayed the saved attachment. This is application-level insert-only behavior, without immutable storage guarantees.

## Results

| Experiment | Observed result |
| --- | --- |
| Process exit after insert before commit | Zero committed rows |
| Six competing processes after interruption | One insert, five replays, one row |
| 27 negative submissions against the populated ledger | All rejected. Eleven issue, project, repository and board variants, twelve source, path, graph and history variants, four proof or conflicting payload variants. Final clean replay retained one row. |
| Disposable Git commits | An unrelated board-only descendant replayed. Changed #1239 text and identical tree with unrelated ancestry failed. |
| Fresh database with substitute first | A successful /usr/bin/true command using the same operation, cycle and source label passed with its own internally consistent checkpoint. This is a false acceptance. |
| Separate saved original checkpoint | Rejected that substitute before any insert. Original evidence then attached once. Both files were local, so independent custody remains unproved. |
| Stale snapshot | A cached snapshot still attached after a simulated change. Reading the changed copy refused the attachment. There is no atomic check across GitHub, Git and SQLite. |

## Decision

Keep the original GitHub and v0 workflow authoritative. Use a link for advisory evidence only. Before assigning delivery credit, demonstrate a trusted runner binding the actual command, inputs and outcome to an independently retained receipt. Revalidate current authorities at consumption and hold on disagreement or unavailable sources. A stale attachment must not remain eligible simply because it exists. Full parent file pins can also invalidate evidence on unrelated edits within the parent. No backlog conversion or product refactor is indicated by this result.

## Independent review and Agent Cost

Grok 4.7 returned PASS on the narrow advisory inference from an experiment summary. The reviewer emphasized that the observed concurrency and interruption cases do not establish general commit safety. No implementation or delivery approval. Private spike-1353 manifest SHA-256 836db84e77e09def6ec666d33668239a05ca8ef7768df9d5e2b2c952176ed59f. One grok-4.7-build receipt 154211da4bc42072f36b8a21fd61a86d55af18e82e11414354972ef196009aee. Partial coverage within the research timebox. Actual unknown. Linked PR inapplicable for planning-only research.

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 | 1,536 | 18,680 | 1,446 | 0.01591336 | Unknown |
