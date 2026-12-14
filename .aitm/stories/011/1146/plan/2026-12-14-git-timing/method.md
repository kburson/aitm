# Measurement method and reproduction

This is a local, advisory performance spike for #1146 on the [pinned trunk](https://github.com/kburson/aitm/tree/ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21). The [host, Git binaries, wheels, fixture trees and digests](environment.json) identify the inputs. The [previous feasibility checkpoint](../2026-12-14-installed-checkpoint.md) identifies the disposable trial. The [#694 inventory](../../../../006/694/plan/2026-12-13-git-operations.md) identifies the native witnesses and write scenarios. No hosted network timings are included.

## What one observation measures

- **Direct Git wall** measures elapsed time around a synchronous Git call from the parent process. It includes launch, argument and pipe handling, the Git operation, waiting for helpers and collection of results. A parent call that invokes helpers counts once. Child times are not added again. The adapter probe measures from Popen construction through the first completed wait or poll. The installed read and write probes time subprocess.run. These are wall measurements, not CPU times.
- **Internal Git** uses the top-level Git Trace2 atexit t_abs value. Ten separate diagnostic repeats record this alongside direct elapsed time. The paired difference includes work outside the Git timer and probe overhead. It cannot isolate the OS loader or interpreter cost. The diagnostic runs are excluded from calibration and validation. Some native fixtures already require Trace2. Their normal setup is preserved in the scored runs. Diagnostics add the event destination only where missing.
- **CLI wall** covers a fresh installed process through exit with captured JSON. Outside Git is the per-run remainder of CLI wall after subtracting the sum of direct synchronous waits. CLI startup, imports, SQLite, reducers and shutdown remain in that remainder. The five bare runs per build and route are uninstrumented sanity checks. They do not provide a correction factor.
- Each route uses the same pinned C49/C52 one-story warm-index fixture as the prior spike. Every result must complete, read the expected indexed tree and match full JSON after dropping only the invocation ID. Explanations must contain guard evidence. Order alternates within pairs and route order is shuffled. No output is replayed. The trial has no release authority.
- The #694 scenarios execute the repository tests in fresh pytest processes. Setup and test-call Git spans are reported separately as well as together. R02 is a driver push including hook execution. G03 and G11 retain shared fixtures. All remotes are disposable local fixtures. G04 follows the current test's two successful applies. The extra TIA unit checks are run alongside its native case. OS-level process ceilings remain independent.
- The write series uses a new disposable bare SHA-1 repository per round and an empty parent. Each timed call writes a shuffled workload of distinct 256-byte files to an unreferenced commit. Initialization, root creation and independent tree, content and empty-ref checks are outside the timer. No publication or CAS is included.
- The standalone launch controls time an empty process and Git version reporting in a temporary directory. They are comparisons, never deductions from the observed totals.

## Interpreting the tables

Use the median of 60 calibration observations as a typical target. The review line is the 58th sorted observation, the finite-sample upper rank ceil(0.95 × 61). It asks for approximately 95% one-sided coverage of a comparable next run under exchangeability. That coverage is a proposed operating choice. It is not a property guaranteed by a single laptop session. The ordinary nearest-rank p95 is the 57th value. No outliers were removed. Each threshold applies to the directly observed sum within one run. Do not add medians or percentile values from separate operations.

The subsequent 20 observations are chronological checks. Columns show the later median, count strictly above the original review line and later maximum. An isolated overrun calls for a repeat with the same fixture. Recurring overruns call for inspection of the command sequence, host load, executable, batch size and paths. Report any sustained shift with its raw samples. Do not turn these exploratory lines into CI failures, automatic retries or service timeouts. A machine, Git version, transport, policy, guard path or fixture change needs its own baseline. Zero Git in isolated unit tests remains the expectation.

## Evidence

Run `python3 summarize.py` in a copy of this folder to regenerate the CSV tables from the compressed JSONL. The summary uses only Python's standard library. Raw times are integer nanoseconds. CSV durations are milliseconds rounded to three decimals. Rounding is for display only.

| Raw file | Row definition |
| --- | --- |
| reads.jsonl.gz | Round within mode, fixture, build, mode, full wall, normalized output hash, ordered Git calls. Each call contains command, phase by fixed stack-name priority, exit, input bytes, output bytes, input newlines, direct ns and optional internal ns. |
| adapters.jsonl.gz | Round, group and pytest record with node phases and Git spans. Each call contains node, phase, command, executable, direct ns, exit, then optional internal ns and number of observed Trace2 atexit events. |
| repeat.jsonl.gz | Same schema as adapters, separate follow-up after write measurements. Round −1 is warmup and 0–19 are additional checks against unchanged limits. |
| scale.jsonl.gz | Round, file count, method ns and ordered calls with command, input bytes, output bytes, direct ns and optional internal ns. |
| launch.jsonl.gz | Round, executable, version output, direct ns and optional internal ns. |

For adapters, scale and launch, rounds −11 through −2 are diagnostic, −1 is warmup, 0–59 are calibration and 60–79 are validation. For installed reads the mode names mark these boundaries. The initial read warmup is excluded. The scorer checks read and adapter sequence signatures, scored sample sets and normalized read output identity. The summary checks the uncompressed SHA-256 digests first. The archived rows contain command labels and lengths. Temporary capture and trace files in scratch can contain arguments or paths. Keep them private.

## Repeating the experiment

Copy the probe scripts and hook folder into an empty scratch subdirectory. Its parent D holds two Python 3.13.9 environments called control and trial. Install the locked Core dependencies, test extras and respective non-editable wheels there. The unmerged experimental patch is separate from this evidence. Use a separate disposable source copy for any trial. To repeat the baseline alone, use a second install of control in the trial slot and label the result accordingly.

With D exported, run fixture.py using the control interpreter from packages/aitm-core with that directory on PYTHONPATH. It constructs both local fixtures. From the pinned repository root run read.py, adapters.py, launch.py, scale.py and finally adapters.py --repeat serially with the same interpreter. The Usage checkout needs its own locked dev environment. Use the specified Homebrew and Apple Git paths on this reference host. The probes use exclusive creation for the sample files. The archived scripts have been formatted for readability. The adapter runner also accepts the follow-up mode. Save the new environment and hashes separately. The fresh fixtures will have their own identities.
