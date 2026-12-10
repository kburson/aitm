# Independent C52 isolation protocol review

Claude session `93283f6f-9e55-4a53-aaac-1e0f45a7402d`. This review evaluates measurement procedure only.

**Verdict: PASS for the procedure, with four conditions to fix in the protocol text before the run.** I'm judging only the protocol, not the timing or source acceptance. I didn't open the harness source, the approved-change doc, or the frozen-reference JSON.

## What the three results show

I recomputed local time as `evaluation_ms + commit_ms`. This matches the recorded `transition_overrun_ms` of 1120.298542.

| Run | Local ms per trial | Misses |
|---|---|---|
| First aggregate attempt | 1022.2, 789.2, 913.8, 1018.5, 1067.6 | 3 of 5 |
| Isolated transition rerun | 902.6, 889.2, 841.9, 913.2, 866.1 | 0 of 5 (max 913.2) |
| Full aggregate repeat | 966.4, 946.3, 929.4, 853.5, 1120.3 | 1 of 5 |

- All three runs used the same Git (2.54.0, Apple Git-157) and candidate `bef354946`.
- Reads and unit budgets passed in both aggregate runs:
  - The `explain` samples top out at 1603.6 ms, against a 2200 ms ceiling.
  - The unit walls run 7.6–9.1 s, with a median of 8.28 s at most.
- So the only failing node is the transition, and the read and unit limits don't need to move.

## Why the procedure is sound

- **The gate is unchanged.** It stays at strictly under 1000 ms for every one of five trials, on the same fixture and native Git, with the same read and unit limits.
- **Only the process order changes.** The transition runs alone first, then the other four nodes run together.
- **Failures stay on the record.** Both aggregate failures and the isolated pass are kept.
- **No load excuse.** Load is recorded but never used to discard a run. This matches the pickup text.

## Issues with maintaining the exact gate

1. **The causal claim is unproven.**
   - There is one isolated run of five trials, against ten aggregate trials with four misses.
   - Isolation is a reasonable hypothesis, but the evidence also fits ordinary variance.
   - The isolated margin is about 87 ms, and aggregate tails reached 1120 ms.
   - Describe isolation as the reference run condition, not as a diagnosed fix. The isolated run could fail on any given attempt.
2. **Headroom looks smaller than the pickup assumed.**
   - The pickup cites a paired native-Git repeat at 732–793 ms.
   - The isolated candidate run is 842–913 ms, about 100 ms slower.
   - That gap is unexplained. Have the next run record it, because it affects how much margin the gate really has.
3. **Retry rules must be fixed before the run.**
   - Today nothing stops "rerun until the isolated node passes."
   - State that the first protocol run on the final candidate decides.
   - A failing isolated run is a failure, and it goes to bounded replan under the #68 acceptance clause.
   - Any extra run is retained and can't replace a failed one.
   - The earlier isolated pass at `bef354946` doesn't count toward the final candidate.
4. **Candidate identity and review.**
   - If the process split is encoded in the harness, the candidate SHA changes. The earlier results are then diagnostic only.
   - The amendment is an addition to the approved measured-gate change. It should be committed and independently reviewed before the run.
   - `.aitm/stories/000/68/plan/2026-12-10-c52-pickup.md` is currently uncommitted (` M`), so it isn't fixed yet.

## Smaller protocol points

- **Node coverage.** Select nodes by exact node ID. Assert that the two processes together cover all five nodes exactly once, with no silent skips or deselects. Require both exit codes to be 0.
- **Claim scope.** The sub-one-second claim holds only for the pinned Xcode Git, on an isolated reference laptop run. PATH Git already hit 1000.86 ms. Say this in `docs/learn/core-performance.md`.
- **Record format.** None of the retained JSONs has a load field. The first attempt has no command or top-level candidate field, and the full repeat has no command. Make the new record include command, candidate SHA, Git path and version, load, per-trial phase spans, and CLI wall.
- **#69 reuse.** The two-process controller has to live in the harness that #69 copies, not in a manual runbook.
