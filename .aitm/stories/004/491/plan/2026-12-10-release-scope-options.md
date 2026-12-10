# #491 release scope options

## Decision in front of the owner

Decide whether Core M1 may proceed under a measured warm-read regression gate with #1146 tracked as a separate optimization. The delivery coordinator can propose the benchmark thresholds from repeatable data and obtain independent review of the exact amendment. The owner does not need to choose a millisecond figure, approve test implementation, or approve the later publication now.

1. **Replace the single target and decouple delivery.** Amend the Core C5 acceptance from a universal 150 ms target to per-command, workload-specific regression limits based on observed complete installed runs. Retain #1146 as a measured optimization follow-up outside the EP22 exit criteria. Begin #68's independent isolation and timing work, followed by #69's portable wheel. This is the recommended path.
2. **Make read timing reporting-only for M1.** Use the same release order and retain the exact warm-read measurements in the qualification manifest. Add an enforceable latency limit after broader baseline data is available. This cuts the target-setting dependency and leaves release-day latency regressions visible in the report.
3. **Keep 150 ms as an M1 release requirement.** Allow candidate-wheel, workflow and observer source to move only after their dependency and source-admission changes are independently accepted. Hold the live Core M1 release and epic closure until #1146 supplies a candidate that passes the original gate. Available experiments provide no reliable delivery estimate for this path.

## Source and release order

- #68 can qualify unit isolation, complete inventory, the eight-worker 10-second laptop lane and the one-second local transition independently of further startup tuning, once the accepted plan and GitHub predecessor edge are reconciled. Include complete installed warm reads as measurable artifacts.
- #69 can prepare its macOS/Linux wheel runner and manifest while #68 is underway. Its final proof incorporates #68’s test-only runner and guard/inventory evidence. #70 can stage workflow and tutorial material, then needs #69's exact candidate receipt for release handoff. #71 can stage read-only observer and fixture work, then needs #70's workflow/manifest contract and each required sibling receipt to integrate the exact tree. Current accepted gates govern merges until the amendment is published.
- #72 follows verified source landing. The separate live publication authorization still identifies exact version, delivered source and expected artifact hash. Use the identical full macOS/Linux installed suite and named laptop lane against the published wheel, retain the C50 one-time 400-sync workload result, then close the epic through the existing release proof.

## Benchmark method for the amendment

Measure the ordinary locked, non-editable CLI in fresh subprocesses. State the OS, interpreter, exact installed distribution, hardware, repository profile, story count, pinned tree and index state. Separate complete `show`, `list` and full `explain`, plus cold index rebuild. Include local and shared file-backed planning, a configured guard path and a larger listing. Compare the same invocation against a pinned baseline with fixed order randomization, enough repeats across separate sessions for a stable upper-tail estimate, and headroom derived from observed variance. Publish the full observed timing as well as any passing margin. Keep action, network, verification and push time separate when checking the local transition contract. Current exploratory data can establish scale and identify a bad target; a formal release threshold needs the declared fixture and repeatability evidence.

## First observed installed baseline

| Pinned warm-index fixture | `show` median | `list` median | Full `explain` median |
| --- | ---: | ---: | ---: |
| Local backlog | 494 ms | 457 ms | 741 ms |
| Local bound Dev to Review, unknown guards | 481 ms | 472 ms | 1,271 ms |
| Shared file-backed, eight stories | 607 ms | 589 ms | Not measured |
| Shared file-backed, 64 stories | 574 ms | 588 ms | Not measured |

The two local cases each used nine fresh installed invocations per command. Shared cases each used seven for `show` and `list`. The shared seed does not have the full configured workflow needed for a valid `explain` timing. The baseline shows the current latency and how much full explanation depends on workflow state. It is one pinned build on one laptop, so select a repeatable reference and a conservative upper-tail margin before enforcing final regression limits. [Raw samples and fixture limits](2026-12-10-installed-read-baseline.json)
