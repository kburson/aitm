# #1249 partial entry record

Keep #1249 and #1243 open. Hold production activation and the next delivery wave.

## Entry tooling

[PR #1257](https://github.com/kburson/aitm/pull/1257) merged at f4c112179b6a5473460eebf70ea1cb101ddcd45f. The [verifier](verified-pr.json) passed for head 08299f626, tested revision b9208d34a and tree 5bc956dd. In [CI](pr-checks.json) all jobs in the pass bucket succeeded. Five were skipped.

- Build and archive the HTML coverage report
- Refresh GitHub Pages
- Publish verified Core release
- Core hosted published-wheel qualification
- Core released wheel

The [candidate selectors](selection.json) used 08299f626 and 44ecf019. The [integrated selectors](integrated.json) used f4c112179 and 81a3fdbb. Both pairs use trees 5bc956dd and 5fc20e1a and the same fourteen guards. The integrated record lists six wheel hashes. Post-merge results were 4,970 Core and 137 GitHub tests passed. The [targeted summary](walk-build.json) reports 214 passed in 2.29 seconds.

The walk revision was b05818f5d. The Core wheel hash matches the candidate and integrated builds. The [walk summary](shared-walk.json) records mode `local`, planning b941446b1, one operation ID, receipt digest ac3017a8, manifest digest 99679ccc and fourteen ordered guard IDs.

## GitHub observations

The [leaf](pilot-2.json) and [parent](pilot-1.json) each have two identical link observations, base d5446dbf, state open and native_signoff false.

| Issue | Target | Head | revision | ready |
| --- | --- | --- | --- | --- |
| Leaf #2 | codex/epic-1 | b0454773 | f6586758 | false |
| Epic #1 | trunk | f6586758 | 0a986b66 | true |

The [single observation set](project24.json) for #1244 matches [two Project 24 reads](board-reads.json) with an empty differences list and seven choices 87423120 through 87423126.

The [Rank log](rank.json) records 301 versus 302, defer of 85baa4ef, a manual repair instruction, readback 301 (9f38dfde) and reset to None (84afaac1). The isolated-adoption baseline 1a847cc89 has native and live Rank 302 at tip 661b9f654.

## Rehearsal

The [rehearsal pins](preview-summary.json) are planning f87cf0124 and input tip 09e6af1f9. The preview counts 678 stories, 9,080 events and 13,715 hashes. Keep #470–521 fenced. [Apply](rehearsal-apply.json) and [replay](rehearsal-replay.json) record operation 27d61d4b, landed revision 71c27af5, tree a9cabe61 and payload digest 70a8d1f2, with replayed false then true. Forward repair e70c8988c has parent 71c27af5. The original tree was 440938e18.

The stale archive snapshot at planning f87cf0124 counts 22 files including 21 data files and the index. Index SHA-256 was 285a442c3ba332efe9fdcd93b8d6c7ce86c4d323187ef1adc72be7d3249e0596. Recapture before freezing.

## Remaining gates

Require native hosted pilot signoff and publication for leaf and epic, authorized historical preparation, approved external closeout storage, an exact frozen rehearsal and independent frozen-package review. Obtain explicit authorization of production operator, recovery owner, scope, window and stop conditions before handoff. Follow the [accepted plan](../../1243/plan/implementation.md) for cutover, readback, recovery and manual closeout. Release the next wave only by separate decision.
