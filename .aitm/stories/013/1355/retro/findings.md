# #1355 · Freshness validation for #1239

**Fresh comparisons detected observed drift. They cannot guarantee that distributed records remain unchanged.** Use them to flag stale evidence at the point of use. Do not reuse an earlier approval.

## Experiment

Read the repository and issue through GitHub, selected Project 24 fields and both remote Git heads with no-cache requested. Read Git objects by revision locally. Resolve twice. Require both reads to match the saved pin, including issue state, ID, update time and body, board fields, code commit and tree, project UUID and hashes of the six story and event files for #1, #1239 and #1240. Require a descendant of the pinned planning base and a stable planning head across the pair. An exception or unavailable source stops the comparison. The research script does not fetch missing objects or repair history.

| Test | Result |
| --- | --- |
| Fresh live pairs after restart | Matched |
| Fifteen changes during reads | Held on issue ID, body, state, update time, board status, rank, estimate, repository ID, project UUID, code revision, tree, target history, parent membership, dependency or story text |
| Missing issue, board, repository, planning or code, plus a simulated timeout | All held |
| Disposable planning commits | Changed #1239 and rewritten ancestry held. Unrelated board-only change held while moving, then passed when stable |
| Two copies of an old snapshot while current state differed | Passed incorrectly if trusted as fresh |
| Change restored between observations | Undetected in simulation |
| Persistent change after the final read | Earlier verdict stayed positive. The next fresh comparison held |

## Decision

The consumer must retrieve its own current inputs. Hold on disagreement or unavailable evidence and retry a moving head. Recheck at each consequential operation. This exercise could not guarantee cache behavior or make GitHub, Projects and local storage atomic. Use conditional writes where available and reconcile uncertain outcomes before retrying. Whole-file pins can also flag incidental parent edits. No live writes to the subject were tested.

## Combined #1354 and #1355 control

Private installation at f4c112179b6a5473460eebf70ea1cb101ddcd45f, planning base 05b34476dfb33386f163527c65ef6f2820a40526. Retained #1353's exact historical parent draft allowance and documented issue prose rank exception (140.6 versus planning and board 330). Strict text matching still failed. These exceptions are specific to this fixture.

With a fresh test ledger the consumer held a simulated closed issue before creating any entry. A pair of live reads allowed the original receipt once. A simulated closure held the retry. The next live pair returned replay without new credit. All credit was synthetic and private. This sequence leaves a window between reads and consumption. No product, pilot, subject, or delivery changes.

## Independent review and Agent Cost

One Grok 4.7 review of both experiment summaries returned PASS separately on the advisory inferences. No implementation approval. The combined control was verified locally in addition to the reviewed cases. Shared receipt 441d754d46ae4098bfa2bb87bd9dfea83d3b3308b1fcb99190895df9055f8cb7. Private spikes-1354-55 evidence manifest 1fed1637088bd75e1febfc32fd2eb215367a00527a41c39e8148d61173dd8e78. Shared review cost counted once on #1354. Partial session coverage within the research timebox. Actual unknown. Linked PR inapplicable for planning-only work.

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 shared review | Shared | Shared | Shared | Counted on #1354 | Unknown |
