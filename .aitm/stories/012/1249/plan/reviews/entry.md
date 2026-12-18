# Independent entry evidence review

The operator retained the original requests and responses privately. The dispositions below cover only the preliminary evidence and the hold, pending the final frozen review.

## Grok 4.7 · entry-review

Session 01a2879e-accd-7af3-bdd5-c93ae69587d2 · Request SHA-256 7b8670d17f224e9fad93bec869988467f470e2355885b48eb1dbf2d885c3fd8b

**REQUEST_CHANGES.** The evidence supports keeping **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. It does not yet support an accurate qualified partial record, because several audit claims do not match the supplied artifacts.

The hold itself is supported. PR **#1257** is merged, hosted checks passed, and **#1249** stayed open. Pilot issues **#1** and **#2** are still `open` with `native_signoff: false`. No production authorization, freeze, launcher switch, or writer handoff is recorded. The local walk is `mode: local` and is not a native terminal receipt.

### Corrections

1. **Profile pins conflict until they are labeled.** `selection.json` binds the same guard list and digests to `08299f626…` / `44ecf019…`. The wheeled integrated document binds those same digests to `f4c112179…` / `81a3fdbb…`. Trees `5bc956dd…` and `5fc20e1a…` match across the pair. State that the first pair is the pre-merge candidate and the second is the post-merge pin. The current qualified pin is the merge revision, not `08299f626`.

2. **The adopt line is not two agreeing reads.** The log is `1a847cc89bb61e67c85c653337a305870f5fb1ecafc2f9c74fed4dbb68b09ceb` (64 hex) and `661b9f65474a1327c6ad3dd506aa1273a01bbaea` (40 hex). Name each value. The deferred drift, manual restore to Rank **301**, and blank reset are supported. A fresh Adopt of **302** is not in that line.

3. **Project 24 is one observation set.** `project24.json` has one value per field and the seven choice pairs `87423120`–`87423126`. It does not contain two reads or a comparison result. Attach both reads and the diff, or describe this file as a single complete read of **#1244**.

4. **Migration receipts show one payload tree hash, not 13,715 hashes.** Apply and replay share operation `27d61d4b…`, landed `71c27af5…`, tree `a9cabe61…`, and payload tree `70a8d1f2…`, with `replayed` false then true. Keep the claim at that receipt. The counts 678, 9,080, and 13,715, and scratch `09e6af1f9`, are not in the receipts.

5. **Project 26 witnesses are one record each.** Leaf `f6586758…` ready false, epic `0a986b66…` ready true, both open, both `native_signoff` false. “Confirmed twice” and “both ordered merge parents” are not in those records.

6. **The packaged walk SHA is not the merge SHA.** The 812.08s run is one packaged test on a wheel built at `b05818f5d` whose Core hash `bc8287e1…` equals the integrated wheel list. Hosted CI `tested` is `b9208d34…`, while PR head is `08299f626…`, on the same tree `5bc956dd…`. The 4,970 and 137 passes match the short logs. The figure 214 is not in those logs. `b05818f5d` does not appear in the integrated or PR records.

7. **Archive count.** The hash line starts with **22** and index `285a442c…` at planning `f87cf0124…`. “21 file hashes and the index hash” matches 22 only if the index is included in the 22. Say that explicitly. The snapshot is already marked stale.

Deferrable drift evidence that does match: live Rank 302 versus planning Rank 301, decision `85baa4ef…` deferred, manual readback 301, and reset to `None`. Forward repair `e70c8988c` parents published `71c27af5…` and restores tree `440938e18b28f23a6e25e1a2465d7106d5a00cad`, with no intervening writes.

### Outstanding gates

- Re-estimate entry effort before pickup.
- Crash, reopen, stale-pin, and rollback exercises, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.

This is not cutover approval and not a frozen-package acceptance.

## Grok 4.7 · entry-review-2

Session 01a287a3-6d7a-79e3-a89d-480209bf1e65 · Request SHA-256 eff3a06821c4b16eec47dc1834e327cf16b12102996d6c94465e0d76dc006509

**REQUEST_CHANGES.** The evidence supports keeping **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. The revised record fixes the pin labels, the Project 24 split, the archive count, and the forward-repair parent. It still states several results the artifacts do not contain.

The hold is supported. PR **#1257** shows `status: pass` for head `08299f626…`, tested `b9208d34a…`, on tree `5bc956dd…`. Pilot issues **#1** and **#2** are `open` with `native_signoff: false`. No production authorization, freeze, launcher switch, or writer handoff is recorded. `shared-walk.json` is `mode: local`.

### Corrections

1. **The 302 line is a baseline match, not a fresh Adopt.** `baseline/1a847cc89…` has native and live Rank **302**, tip `661b9f654…`. That tip’s history parent is `b91bfed0f…` (Rank 301). The log line is only `isolated adoption verified` plus those two digests: the 64-hex baseline id and the 40-hex commit. Decision `85baa4ef…` is the deferred 301-vs-302 drift. Decision `ea906824…`, at the same time as the 302 baseline, still has tip `b91bfed0f…`, native **301**, live **302**. Delete “second edit,” “Adopt decision,” and “expected-tip update.”

2. **The Core wheel hash is not tied to trunk `dafc274f3`.** `walk-build.json` builds the wheel at `b05818f5d…` with Core `bc8287e12…`, and that same Core hash appears on candidate `08299f626…` and integrated `f4c112179…`. `dafc274f3…` is the PR base and the isolated rehearsal trunk. The unlabeled lines `4970 passed` and `137 passed` occur once; do not assign them to both the candidate build and the integrated wheels. `214 passed in 2.29s` is only the targeted summary string. It does not list aggregate, checkpoint, drift, recovery, or guard-failure cases.

3. **13,715 is a preview count plus one tree hash.** `preview-summary.json` has `stories: 678`, `events: 9080`, `hashes: 13715`, scratch tip `09e6af1f9…`, and the sentence that 13,715 payload files match `70a8d1f2…`. Apply and replay still share operation `27d61d4b…`, landed `71c27af5…`, tree `a9cabe61…`, payload tree `70a8d1f2…`, with `replayed` false then true. They do not list 13,715 digests.

4. **The local walk record is the JSON fields only.** `shared-walk.json` has planning `b941446b…`, one operation, receipt `ac3017a8…`, manifest `99679ccc…`, fourteen ordered guard ids, and `mode: local`. It has no remote, no replay, no CloseReceipt revalidation, and no per-guard seal refusal. The “cached views” failure and refresh narrative is also absent.

5. **Pilot parent arrays are not the parents of the merge revisions in the table.** Leaf revision `f6586758…` is `ready: false`; its `head` is `b0454773…` on base `d5446dbf…`, with two identical link reads. Epic revision `0a986b66…` is `ready: true`; its `head` is `f6586758…` on the same base, with two identical link reads. Both are open and `native_signoff: false`. Say that, and drop “reachability” and “reviewed trees” as separate verified results. `ready` is not a release.

6. **Unsupported drift sentence.** Rank 302 versus planning Rank 301, defer of `85baa4ef…`, manual readback **301** (`9f38dfde…`), and reset to `None` (`84afaac1…`) match the log. “The GitHub adapter refused an unsupported conditional setter” does not appear.

These parts match and should stay: pre-merge pins `08299f626…` / `44ecf019…` versus post-merge pins `f4c112179…` / `81a3fdbb…`; trees `5bc956dd…` and `5fc20e1a…`; the same fourteen guards and digests; `project24.json` as one #1244 read; `board-reads.json` as two identical reads with `differences: []` and choices `87423120`–`87423126`; archive line `22` at planning `f87cf0124…`, index `285a442c…`, explicitly 21 data files plus the index, already stale; forward repair `e70c8988c…` parented on `71c27af5…` restoring tree `440938e18…`.

### Outstanding gates

- Re-estimate entry effort before pickup.
- Crash, reopen, stale-pin, and rollback exercises, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.

This is not cutover approval and not a frozen-package acceptance.

## Grok 4.7 · entry-review-3

Session 01a287a4-acd7-7ef0-92fe-afed2706f019 · Request SHA-256 75b6fdb92d2e1ecdc239a78dd3ab3dca26e3abdd7dc8daea3d3747034ec15c1c

**REQUEST_CHANGES.** The evidence supports keeping **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. The revised record corrects the earlier false Adopt, wheel-to-`dafc274f3`, 13,715-digest, local-walk, and adapter-refusal claims. It still states a few results the artifacts do not contain.

The hold is supported. PR **#1257** is `status: pass` for head `08299f626…`, tested `b9208d34a…`, on tree `5bc956dd…`. Pilot issues **#1** and **#2** are `open` with `native_signoff: false`. `shared-walk.json` is `mode: local`. No production authorization, freeze, launcher switch, or writer handoff is in the packet.

### Corrections

1. **`ready` is still labeled as a release.** Leaf `f6586758…` is `ready: false`; epic `0a986b66…` is `ready: true`. Both are `open` and `native_signoff: false`. The epic head is `f6586758…` on base `d5446dbf…`; the leaf head is `b0454773…` on that same base; each has two identical link reads. Targets in the records are `codex/epic-1` and `trunk`, without an `origin/` prefix. Rename the column to `ready` and drop `origin/`.

2. **The verifier does not list merge parents.** `verified-pr.json` has head `08299f626…`, base `dafc274f3…`, and tree `5bc956dd…`. `integrated.json` repeats that tree at `f4c112179…`. Delete “both parents … matched.”

3. **Six wheel hashes are present; a dependency list is not.** `integrated.json` lists the six wheel SHA-256 values, including Core `bc8287e12…`, which also appears on the `b05818f5d…` walk build and candidate `08299f626…`. It has no dependency list and no normalization step. `4970 passed` and `137 passed` stay post-merge only. `214 passed in 2.29s` stays the targeted summary string.

4. **Unwitnessed bridge and linkage sentences.** No artifact records host-unbound, no managed lifecycle runtime, an authenticated `kburson` session, or a post-merge link from **#1249** to PR **#1257**. `project24.json` is one **#1244** read whose `linked-pr` is **1251**. Delete those sentences.

These parts match and should stay: pre-merge pins `08299f626…` / `44ecf019…` versus post-merge pins `f4c112179…` / `81a3fdbb…`; trees `5bc956dd…` and `5fc20e1a…`; the same fourteen guards; `project24.json` as one **#1244** read; `board-reads.json` as two identical reads with `differences: []` and choices `87423120`–`87423126`; Rank **301** versus **302**, defer of `85baa4ef…`, manual readback **301** (`9f38dfde…`), reset to `None` (`84afaac1…`), and baseline `1a847cc89…` matching native and live Rank **302** at tip `661b9f654…`; preview `678` / `9080` / `13715` against payload tree `70a8d1f2…`; apply and replay sharing operation `27d61d4b…`, landed `71c27af5…`, tree `a9cabe61…`, with `replayed` false then true; archive line `22` at planning `f87cf0124…`, index `285a442c…`, 21 data files plus the index, already stale; forward repair `e70c8988c…` parented on `71c27af5…` restoring tree `440938e18…`; local walk planning `b941446b…`, one operation, receipt `ac3017a8…`, manifest `99679ccc…`, fourteen ordered guard ids, `mode: local`.

### Outstanding gates

- Re-estimate entry effort before pickup.
- Crash, reopen, stale-pin, and rollback exercises, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.

This is not cutover approval and not a frozen-package acceptance.

## Grok 4.7 · entry-review-4

Session 01a287a6-3076-7ac1-8b0e-bce455d691cd · Request SHA-256 a20a948fdd0da7bee97ed422dc6284a4b6dfc20cfa15251872908cbc2556a08f

**REQUEST_CHANGES.** The evidence supports keeping **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. The revised record fixes the earlier false Adopt, wheel-to-`dafc274f3`, 13,715-digest, local-walk, parent-match, dependency-list, and adapter-refusal claims. A few sentences still state results the artifacts do not contain.

This is not cutover approval and not a frozen-package acceptance.

### Corrections

1. **The leaf “Merge” cell is the revision, and the leaf head is omitted.** Leaf `revision` is `f6586758…` with `ready: false`; epic `revision` is `0a986b66…` with `ready: true`. Leaf head is `b0454773…` and epic head is `f6586758…`, both on base `d5446dbf…`, each with two identical link reads. Targets are `codex/epic-1` and `trunk`. Name the column `revision`, and state both heads. The records do not name Project 26.

2. **`b05818f5d…` is the walk revision, not the candidate.** `qualification` / walk-build labels `walk.revision` `b05818f5d…`, `candidate.revision` `08299f626…`, and `integrated.revision` `f4c112179…`, with one Core wheel `bc8287e12…`. In the migration section, drop “installed candidate from `b05818f5d`.”

3. **The rehearsal bundle does not pin trunk `dafc274f3…`.** That commit is the PR **#1257** base in `verified-pr.json`. The rehearsal artifacts pin planning `f87cf0124…`, input tip `09e6af1f9…`, published `71c27af5…`, payload tree `70a8d1f2…`, and forward repair `e70c8988c…` parented on `71c27af5…`. Delete “trunk `dafc274f3`” from the bundle sentence.

4. **Unwitnessed transport and policy sentences.** No rehearsal artifact records a file-only remote, an isolated home, absent credentials, a disposable declaration, or that the run used the committed policies. Delete those clauses. Keep the preview counts, the two receipts, and the archive line.

These parts match and should stay: pre-merge pins `08299f626…` / `44ecf019…` versus post-merge pins `f4c112179…` / `81a3fdbb…`; trees `5bc956dd…` and `5fc20e1a…`; verifier head `08299f626…`, tested `b9208d34a…`, status pass, same tree; the same fourteen guards; six wheel hashes and no dependency list; `4970 passed` and `137 passed` as post-merge only; `214 passed in 2.29s` as the targeted summary; `project24.json` as one **#1244** read; `board-reads.json` as two identical reads with `differences: []` and choices `87423120`–`87423126`; Rank **301** versus **302**, defer of `85baa4ef…`, manual readback **301** (`9f38dfde…`), reset to `None` (`84afaac1…`), and baseline `1a847cc89…` matching native and live Rank **302** at tip `661b9f654…`; preview `678` / `9080` / `13715` against payload tree `70a8d1f2…`; apply and replay sharing operation `27d61d4b…`, landed `71c27af5…`, tree `a9cabe61…`, `replayed` false then true; archive line `22` at planning `f87cf0124…`, index `285a442c…`, 21 data files plus the index, already stale; local walk planning `b941446b…`, one operation, receipt `ac3017a8…`, manifest `99679ccc…`, fourteen ordered guard ids, `mode: local`.

### Outstanding gates

- Re-estimate entry effort before pickup.
- Crash, reopen, stale-pin, and rollback exercises, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.

## Grok 4.7 · entry-review-5

Session 01a287a8-56ea-7e71-97db-5ca874f601aa · Request SHA-256 53fff75f9264ce088af01a81ff7a1b7144b2ce4d358bbdf96125d65b07be49e5

**REQUEST_CHANGES.** The evidence supports keeping **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. The revised record applies the earlier corrections on revision versus head, the walk revision versus the candidate, the rehearsal pins, and the transport and policy sentences. A few sentences still state results the supplied artifacts do not contain.

This is not cutover approval and not a frozen-package acceptance.

### Corrections

1. **Archive contents are not in the archive line.** The line supports 22 verified files (21 data files plus the index), index `285a442c3ba332efe9fdcd93b8d6c7ce86c4d323187ef1adc72be7d3249e0596`, planning `f87cf0124`, and a stale snapshot that must be recaptured before any freeze. Delete the claim that a private rehearsal copied each bootstrap issue, project fields, PR links, planning stream, and header into a new directory.

2. **`pr-checks.json` did not all pass.** Say that every job in the `pass` bucket succeeded, and that these five were `SKIPPED`: HTML coverage report, Refresh GitHub Pages, Publish verified Core release, Core hosted published-wheel qualification, and Core released wheel. Keep the verifier result separate: `verified-pr.json` has `status: pass`, head `08299f626`, tested `b9208d34a`, and tree `5bc956dd`.

3. **The walk mode is `local`.** In the installed-checks paragraph, say the shared-walk summary has `mode: local`, planning `b941446b1`, one operation id, receipt `ac3017a8`, manifest `99679ccc`, and the fourteen guard ids in that order. Delete “local-provider” and “No field mutation was requested.” The board artifact supports two identical reads, `differences: []`, and the seven choices `87423120`–`87423126` against the single **#1244** `project24.json` observation set.

4. **Rank wording.** Say the log records defer of `85baa4ef`, the manual repair instruction, readback **301** (`9f38dfde`), and reset to `None` (`84afaac1`). Say `1a847cc89` is the isolated-adoption baseline whose native and live Rank are **302** at tip `661b9f654`. Delete “disposable Git commit.” Say the rehearsal pins are planning `f87cf0124` and input tip `09e6af1f9`.

These parts match and should stay: leaf revision `f6586758…` with `ready: false` and head `b0454773…` on `codex/epic-1`; epic revision `0a986b66…` with `ready: true` and head `f6586758…` on `trunk`; both bases `d5446dbf…`; two identical link reads; `native_signoff: false`; open state; pre-merge pins `08299f626` / `44ecf019` versus post-merge pins `f4c112179` / `81a3fdbb`; trees `5bc956dd` and `5fc20e1a`; six wheel hashes and no dependency list; post-merge `4970 passed` and `137 passed`; targeted `214 passed in 2.29s`; packaged walk `1 passed in 812.08s` on walk revision `b05818f5d` whose Core wheel `bc8287e12` matches the candidate and integrated Core wheel; preview `678` / `9080` against payload tree `70a8d1f2`; apply and replay sharing operation `27d61d4b`, landed `71c27af5`, tree `a9cabe61`, `replayed` false then true; forward repair `e70c8988c` parented on `71c27af5` with original tree `440938e18`; remaining `#470`–`#521` (52 entries).

### Outstanding gates

- Re-estimate entry effort before pickup.
- The second drift choice is not recorded. Crash, reopen, stale-pin, and rollback exercises remain open, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.

## Grok 4.7 · entry-review-6

Session 01a287ac-32c2-7212-b71b-efbde05944c7 · Request SHA-256 a0e80397ee323f2024b468996cefe6e26d3e94907dd20661f71928f491768bcf

**ACCEPT.** The revised record matches the supplied artifacts and supports holding **#1249** and **#1243** open, with entry tooling merged at `f4c112179b6a5473460eebf70ea1cb101ddcd45f` and no activation. This is not cutover approval and not a frozen-package acceptance.

### Outstanding gates

- Re-estimate entry effort before pickup.
- The second drift choice is not in the operator log. Crash, reopen, stale-pin, and rollback exercises remain open, plus installed signed-checkpoint replay, no-send restart, disposal without related mutations, exact aggregate batch, and lost-ack probes, each with command, target, version, and verdict.
- A current external archive for all seven bootstrap issues after later edits, with owner decisions on historical preparation. No v0 appends to converted native streams and no invented native proof.
- A new declaration from the exact frozen refs and the selected committed policy. Compare replay only with that prediction. The **#1245** transcript is procedure evidence, not the digest oracle.
- Qualified hosted session for leaf and epic: independently authenticated source and signer, guarded terminal effects, one native terminal transaction per subject, and independent post-publication comparison. Manual merges, a bare REST token, the **#524** disposable provider, and dummy evidence do not supply this.
- Separate production authorization of the frozen inputs, the five-hour window, the operator, and the stop conditions. Inside that window only: quiesce triggers, drain Sync Blocked-By jobs, managed-target suppression, observation-only check, ref recheck, and cutover compare-and-swap.
- On drift: abort, fence writers, renew the declaration, repeat the affected rehearsal, and obtain fresh approval outside the window.
- After publication, use a reviewed forward repair. Do not rewind shared planning.
- Closeout archive: signoff, review, merge ledger, migration report, timing, and Agent Cost with gaps; issue, field, blocker, and planning match; unfreeze only after operator acceptance and pilot readback; next-wave decision recorded separately.
- Keep enforcement as it is. Do not automate PR mutations under **#1176**.
