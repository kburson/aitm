# #1146 · Git execution baselines, 14 December 2026

**Use separate expectations for each workload.** On this M1 Max, Git alone took 184 ms for a typical installed `show` and 797 ms for a bound development `explain`. Even the experimental wheel spent 158 ms and 479 ms respectively. The existing 135 ms standalone checkpoint cannot describe the observed performance of either build. This spike leaves it and the [M1 release gates](../../../../004/491/plan/2026-12-10-approved-measured-read-gate.md) unchanged.

Each **target** is the observed median of 60 runs. Each **review limit** is the 58th sorted time from those runs, chosen for roughly 95% one-sided coverage. **Above** counts exceedances in 20 later runs excluded from calibration. All durations below are milliseconds. Use the limits to investigate comparable runs on this host. A single session does not establish cross-machine failure thresholds. [Method and reproduction](method.md) · [Inputs and sample hashes](environment.json)

## Installed reads

Time from invocation of each Git subprocess through result collection, summed per read. CLI includes that time. Both builds returned matching normalized JSON on all 640 scored reads. Backlog explanation examines one guard. Bound development explanation examines two and reports the refused transition. No transition ran.

| Build | Read | Git calls | Git target | Git review limit | Above | CLI median |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Trunk | show | 22 | 184.3 | 244.0 | 0 | 453.6 |
| Trunk | list | 22 | 188.2 | 254.5 | 1 | 459.8 |
| Trunk | backlog explain | 39 | 342.1 | 395.5 | 1 | 739.2 |
| Trunk | bound explain | 92 | 796.8 | 926.3 | 0 | 1221.2 |
| Trial | show | 19 | 158.2 | 206.1 | 2 | 370.7 |
| Trial | list | 19 | 157.7 | 223.9 | 0 | 373.5 |
| Trial | backlog explain | 24 | 206.6 | 252.8 | 0 | 548.3 |
| Trial | bound explain | 57 | 479.3 | 566.6 | 0 | 838.3 |

Each build stayed within its Git limits on 78 of 80 later reads. Whole-process variation was different. Trial show exceeded its CLI review line on 4 of 20 later runs. A 1555 ms trunk list sample spent 1345 ms outside Git. Even the trial's median time outside Git alone was 212–364 ms across the four routes. Investigate startup and imports independently.

### Where bound explanation spends Git time on trunk

| Subsystem | Calls | Target | Review limit | Above |
| --- | ---: | ---: | ---: | ---: |
| Live refs | 31 | 259.7 | 313.8 | 0 |
| Paths and contents | 19 | 173.8 | 202.8 | 0 |
| Commit and tree identity | 18 | 159.4 | 192.4 | 0 |
| Repository and worktree | 10 | 81.3 | 103.5 | 2 |
| Ref name validation | 10 | 79.2 | 94.9 | 2 |
| Ancestry | 4 | 35.8 | 49.4 | 1 |

By execution phase, guard evaluation accounted for 54 calls and 464 ms on trunk, falling to 32 and 265 ms in the trial. This phase crosses subsystem boundaries. Compare the [route, subsystem, phase and command totals](reads.csv) independently. Start by removing repeated immutable reads within a single request while preserving fresh ref, worktree and ancestry observations. The trial shows the reduction already achieved experimentally.

Across 17,640 calibration calls the [14 command types](commands.csv) had individual median elapsed times of 7.69–8.84 ms. In [separate traced runs](diagnostics.csv), Git's internal medians were 0.82–1.91 ms per command type. Bound explanation on trunk measured 822 ms of direct Git wait versus 136 ms inside the top-level Git timers. The difference includes launch and collection costs. The data do not support subtracting a fixed launch cost.

## Native Git adapter tests

Elapsed Git time per complete scenario, including Git calls from shared fixture setup. Each push or fetch includes its local helpers. R02 includes hook execution. The expected negative cases passed. A nonzero Git status can be the expected result.

| Scenario | Direct calls | Target | Review limit | Above | Repeat above | Inside Git¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G01 Pinned object lookup | 6 | 49.7 | 68.8 | 3 | 1 | 8.0 |
| G02 Linked worktree and atomic ref updates | 5 | 46.9 | 55.8 | 3 | 3 | 9.2 |
| G03 Remote observation and private fetch | 6 | 91.4 | 118.8 | 2 | 0 | 44.2 |
| G04 Two patch applications | 2 | 20.7 | 32.4 | 2 | 2 | 1.8 |
| G05 Usage pinned inputs | 5 | 96.3 | 126.0 | 3 | 0 | 7.5 |
| G06 Usage leased push | 2 | 87.2 | 111.2 | 1 | 0 | 48.8 |
| G07 Test impact analysis | 7 | 134.8 | 179.1 | 2 | 0 | 9.7 |
| G08 Dashboard read | 5 | 40.5 | 53.0 | 3 | 0 | 5.9 |
| G09 Trusted CI read | 6 | 123.4 | 163.4 | 1 | 0 | 7.8 |
| G11 Core leased push, stale rejection and readback | 3 | 97.2 | 132.3 | 1 | 2 | 66.7 |
| R02 Dry-run push with hook chain | 1 | 455.2 | 581.6 | 1 | 1 | 461.1 |

¹ Median of ten separate Trace2 runs. Internal push time includes waiting for helpers and hooks. G03 includes two setup calls. G11 includes the successful setup push. Their test bodies alone took 74.3 and 31.8 ms respectively.

The initial 20 later rounds exceeded the limits 22 times in 220 comparisons. Eight occurred together in round 75, including the slowest G01, G02, G03 and G11. All samples remain in the record. After the write series, a further 20 rounds with unchanged limits exceeded them 9 times in 220 comparisons. Across both checks G02 exceeded its line 6 times in 40, G04 4 times in 40. Treat these two limits with particular caution.

Git executable matters. In this session version reporting alone took a median 6.5 ms via Homebrew Git 2.42.1 and 16.2 ms via Apple Git 2.54.0. The no-work process took 2.4 ms. G05, G06, G07 and G09 used Apple Git. G08 used Homebrew Git. Their different workloads and binaries prevent attributing timing differences to a single cause.

[Validation rounds](validation.csv) · [Internal time by operation](adapter-internal.csv) · [Per-operation and setup breakdown](adapters.csv) · [Command order, executable and exit status](sequence.csv) · [Internal timing](adapter-trace.csv)

## Unpublished commit creation

Each fresh write against the empty parent uses six fixed Git calls plus one hash-object per distinct 256-byte file. Compare like sizes. The following times exclude independent verification and publication.

| Files | Direct calls | Target | Review limit | Above |
| --- | ---: | ---: | ---: | ---: |
| 1 | 7 | 62.2 | 84.8 | 0 |
| 5 | 11 | 100.0 | 134.9 | 0 |
| 9 | 15 | 136.8 | 179.7 | 0 |
| 10 | 16 | 145.2 | 188.8 | 0 |
| 14 | 20 | 182.4 | 226.3 | 1 |
| 15 | 21 | 192.7 | 286.6 | 0 |
| 20 | 26 | 239.4 | 321.2 | 0 |

[Write operations and full method timing](scale.csv) · [Standalone launch controls](launch.csv)

The median difference between one and 20 files was 177.1 ms, about 9.3 ms per additional file across those endpoints. One of 140 later writes exceeded its size-specific line. The 15-file calibration maximum was 646 ms. Preserve the full distribution when comparing write changes. These observations cover small files, an empty parent and no ref update.

## How to use these expectations

1. Match the fixture, binary, build, guard path and input size. Compare the observed call sequence first. Extra calls and slower individual operations require different fixes.
2. Use the trunk medians as current expectations and the trial medians as demonstrated comparisons for read optimization. Compare repeated runs against the same baseline. Check startup controls when unrelated workloads slow down together.
3. Treat upper lines as investigation triggers. Before enforcing limits, repeat on independent days and each intended runner class. Keep correctness checks and process-count gates separate. This spike covers local transport only.

[Raw installed reads](reads.jsonl.gz) · [Adapter runs](adapters.jsonl.gz) · [Adapter follow-up](repeat.jsonl.gz) · [Writes](scale.jsonl.gz) · [Launch controls](launch.jsonl.gz) · [Recompute tables](summarize.py)
