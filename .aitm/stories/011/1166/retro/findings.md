# #1166 · SQLite rollback journal race

**Finding.** A writer removes the rollback journal while a concurrent ledger caller inspects it. On this APFS laptop, lstat can return a regular, owner-matched 0600 file with zero remaining links. [DispatchLedger._owned](https://github.com/kburson/aitm/blob/ee85d95963b0599bf625da9b9a78dfa5d17ab614/packages/aitm-core/src/aitm_core/delivery/dispatch_ledger.py#L73-L127) requires exactly one link and raises DispatchHold. The sidecar loop handles an absent name but rejects this transient result before SQLite opens or obtains a transaction lock. The #72 trace did not capture link count, so attribution to that specific event is highly likely but unconfirmed.

## Reproduction

Use the trunk checkout at ee85d95963b0599bf625da9b9a78dfa5d17ab614 and a locked Core development environment. The ledger file was identical at the #72 wheel commit. The [measurements](results.json) are local to macOS 26.6.2 arm64, Python 3.13.9 and SQLite 3.50.4. The probes use disposable storage. Run the following from trunk with the sibling planning checkout.

```sh
p=../planning/.aitm/stories/011/1166/retro
.venv/bin/python -B "$p/observe.py"
.venv/bin/python -B "$p/cases.py"
.venv/bin/python -B "$p/processes.py"
for script in journal-probe recheck; do
  for i in 1 2 3 4 5 6 7 8; do
    .venv/bin/python -B "$p/$script.py" 1000 &
  done
  wait
done
```

- The original test body uses four threads, eight preparations, one shared scope and recovery. A single driver passed 1,000 trials. Eight simultaneous drivers with separate temporary ledgers reproduced 10 holds in 8,000 trials. All 10 captured exception frames showed the exact metadata above and a missing path afterwards.
- SQLite alone in DELETE journal mode, with 3,000 commits and a concurrent sampler, returned 1,545 zero-link samples and 203,698 one-link samples. Samples are correlated and do not measure the probability of a failed transaction.
- An isolated Path.lstat wrapper modeling one recheck passed all 8,000 trials. It rechecked eight times and all eight names were gone. An earlier exploratory run also passed 8,000 with eight disappearances. The retained wrapper separates the observation counters. Neither run is a guarantee against recurrence.
- All 13 synthetic metadata cases passed. Four separate worker processes sharing a ledger per round passed 500 rounds and preserved claim equality and recovery. No recheck occurred in that last test, so it establishes compatibility only.

## Recommendation

Implement a single fresh lstat only for an otherwise valid zero-link rollback journal at both explicit sidecar checks in _open and producer_database. Treat FileNotFoundError on reinspection as the existing absent-sidecar case. Apply full existing validation to any second result. Reject a second zero-link result, multiple links, wrong type, owner or permissions, and propagate other errors through the existing hold path. Keep the main database and all other checks unchanged. The process-wide wrapper is a disposable experiment only.

Add an isolated unit test scripting zero links then absence, valid replacement, repeated zero and unsafe replacement. Verify immediate rejection of initially unsafe metadata and unchanged behavior on the main database. Keep the existing race and recovery tests and verify interrupted transaction recovery against a real hot journal in the release candidate before shipping. Never delete or mutate a journal in this fix.

A SQLite busy timeout acts after this failure. A thread mutex would miss other processes. A new cross-process lock would require all readers and writers to coordinate and would add lock ordering and recovery obligations. Changing journal mode changes persistence and recovery behavior. The targeted recheck preserves SQLite's existing recovery path and adds one metadata call only on the observed race. It does not eliminate every future filesystem race. The separate explain timing miss was outside this investigation.

## Review disposition

The [independent review](review.md) covered [the original experiment](https://github.com/kburson/aitm/commit/0c87772f62b9d7502dc698e6b30bcfb5e69775d2). Its eight rechecks resolved real disappearances. A valid replacement was tested only with synthetic metadata. The original stress probe matched dispatch.sqlite3-journal specifically. The final research wrapper also accepts producer journal names. Keep production handling limited to explicit SQLite rollback sidecars.

After review, running `.venv/bin/python -B "$p/recovery.py"` exercised both real sidecar loops with a simulated zero-link observation followed by absence. Both passed. In a separate phase the probe terminated a disposable SQLite writer with dirty pages and an active rollback journal. The ledger recovered the original commitment, discarded the uncommitted table, removed the journal through SQLite recovery and passed integrity_check. These additions address the review gaps on this host only. Linux and production implementation remain unverified.
