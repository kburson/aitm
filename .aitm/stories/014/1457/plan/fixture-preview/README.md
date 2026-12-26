# #1457 · Disconnected Blocked-By preview

[Results and command matrix](results.md) · [Implementation patch](evidence/feature.diff) · [New tests](evidence/preview-tests.diff) · [Full synthetic diff](reviews/source/full-1.diff) · [Agent Cost](../../story.md#agent-cost)

Both fixture issues reached Done. The parent began in Plan with one child at Ready for Plan. The [installed lifecycle](evidence/ledger-dev.log) took the parent to Dev and the child through Plan and managed pickup to Dev. The [child](evidence/900002-confirmed.json) reached Review and delivered before the [parent](evidence/900001-confirmed.json) passed its aggregate checks. Each closed with fourteen ordered checks and separate terminal validation. The two queued projection audits [for the child](evidence/900002-action-first.log) and [for the parent](evidence/900001-action-first.log) completed with signed readback. Repeating the same action key made no new commit or external write.

## Inspect the run

* [Starting checkpoint](evidence/baseline.log), [installed build](evidence/build.txt), [import pins](evidence/imports.txt) and [earlier continuation](../remaining/README.md).
* [Failing cases](evidence/red.log), [passing tests](evidence/green.log), [write spies](evidence/spies.jsonl), [cold-cache refusal](evidence/prepare-cold.log), [prewarm](evidence/prewarm.json), [installed verification](evidence/test.json), [independent export](evidence/ci.json).
* [Author review](reviews/source/self-review.md), [review activation](evidence/activation.log), [interrupted merge and two reads](evidence/merge.log), [published delivery proof reference](evidence/delivery-event.log).
* [Transport refusals](evidence/negative.log), [leaf missing-proof check](evidence/child-native.log), [parent missing and stale proof checks](evidence/parent-native.log).
* [Detailed effect records](evidence/dispatch.jsonl), [child final read](evidence/900002-final.json), [parent final read](evidence/900001-final.json), [aggregate report](evidence/aggregate.md), [first whole-case audit](evidence/final.json) and [repeat](evidence/repeated.json). Each final audit shows 12 prior effects and 21 additional committed provider writes, 33 total. Each additional write was interrupted and verified without a duplicate. Native claim histories and pending-to-completed action identities are in the audit.

## Direct Grok 4.7 High XPR

Codex authored and responded. Fresh direct CLI session per target, resumed only within that review. Each had a 20-round ceiling using `--model grok-4.7 --reasoning-effort high` with declared manual assurance. Effort selection records the invocation. No separate provider attestation. Per-round prompts, findings, author responses and usage are adjacent to each verdict.

| Exact target | Rounds | Disposition | Validation |
|---|---:|---|---|
| [Design](design.md) | 1 | [Accepted](reviews/design/reviewer-response-1.md) | [Portable](reviews/design/validation.txt) |
| [Execution plan](plan.md) | 2 | [Accepted](reviews/plan/reviewer-response-2.md) | [Portable](reviews/plan/validation.txt) |
| [Offline preparation supplement](preparation.md) | 2 | [Accepted](reviews/preparation/reviewer-response-2.md) | [Portable](reviews/preparation/validation.txt) |
| [Synthetic PR 910002](reviews/source/full-1.diff) | 8 | [Accepted](reviews/source/reviewer-response-8.md) | [Installed record](reviews/source/record.json) |
| [Rehearsal results](results.md) | 1 | [Accepted](reviews/results/reviewer-response-1.md) | [Portable](reviews/results/validation.txt) |

The first source request hit a CLI turn limit without a verdict. The same reviewer explicitly confirmed the six ordered parts and the exact base, head and tree. Only round eight earns source acceptance. The final report review covers the measured rehearsal and its limits.

## Verification and limits

Run `shasum -a 256 -c SHA256SUMS` in this folder to verify all public bytes except the checksum file itself. The [evidence manifest](manifest.txt) is the pre-result subset. The [redaction ledger](redactions.json) records the original and published hashes of the failing test log, verification receipt and second plan request. Their machine-local path prefixes were replaced with placeholders. Exact document targets, verdicts and source review material are preserved.

[Driver excerpts](drivers/) and [review procedures](procedures/) are evidence for inspection. Execution requires the private checkpoint, isolated environment, test authority, fixtures and schema inputs. The reviewed patch is confined to the disconnected consumer. This work supplies no production implementation, real account verification, hosted branch or board operation, hosted CI, PR or cutover authority. Size and Estimate use internal installed transport under operator control. The empty cache required an explicit offline prewarm. The aggregate report retains its original fixture-local links and unknown native usage measures. The two board review subtotals exclude billing and author usage.

Through 08:15 UTC on 26 December 2026, about 79 elapsed minutes including waits in this window plus 181 prior minutes gives about 260 cumulative minutes against a 600-minute cap. Author engagement, token totals and billing remain unknown. #1457 stays open. No issue or Project changes.
