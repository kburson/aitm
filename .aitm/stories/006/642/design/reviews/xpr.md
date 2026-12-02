# Cross-provider peer review: AITM #642 external interface contracts

**Artifact SHA-256:** `4f3cc6899e6289bab35bc94398cf259520368fb2635320b6ec7191b6a98d9ddf`
**Reviewer:** Anthropic (independent; author OpenAI Codex)
**Verdict:** **ACCEPT**

## Assessment against review criteria

- **Typed ownership across production paths.** This holds. The boundaries table assigns an owner to every external family, including CI shell calls, pathlib-based state I/O and generic executors carrying raw argv. *Cutover* step 3 adds an allowlist, a baseline that must shrink, a rejection rule for new bypasses, and an empty baseline at completion.
- **Live contracts vs. workflow behavior tests.** This holds. The *Decision* and the table separate real-runtime witnesses from fake-adapter workflow tests. Step 2 requires a successor for every behavior assertion before an old node is removed.
- **Platform and Git version switching.** This holds. Version selection happens at composition. The matrix records the binary, version and object format. Support claims need evidence, unsupported capabilities are observable, and a missing required runtime fails the job. Windows portable versus native is stated without weakening security properties.
- **Trusted-base CI and continuity.** This holds. *Boundaries* resolves trusted-decision code only from the trusted base or digest-pinned bootstrap inputs, keeps signing checkout-free, and lands adapter dependencies before callers switch. It qualifies the first migration from the old trusted base and fails closed on missing, stale or substituted inputs. That is enough to stop a candidate from selecting or signing its own results, and to keep direct trunk landings continuous.
- **Transport proof.** This holds. File transport qualifies only lease and ref mapping. HTTPS and SSH each need separate evidence or are labeled fixture-only. GitHub API evidence explicitly cannot stand in for Git transport.
- **Credential and fixture isolation.** This holds. PR CI stays credentialless. Live checks use a separately approved target, verify identity before writes, create no issues or PRs, and handle cleanup. Missing prerequisites block the live claim instead of downgrading it silently.
- **Budgets and baselines.** This holds. The design keeps zero workflow Git starts, <10 per endpoint and ≤100 per host, counting setup, teardown and descendants. C08, C24 and TIA remain witnesses, and the hook witness is charged to the Git budget. REST replay and signed offline attestation stay distinct.
- **Owner story requirements.** This holds. Step 5 covers the common label, P2, assignee `kburson`, ≤4h estimates, one PR per story into `trunk`, and plan publication only after accepted design.

## Material findings

None. I found nothing in this revision that would let a conforming plan violate the stated constraints.

## Non-blocking clarifications for planning

1. **Cutover step 4 / gates.** Owner gates must "stay intact," but the design only says to "validate" unit floors and integration ratios. Planning should state that threshold values do not change, only catalog classifications and shard weights.
2. **Decision, matrix aggregate.** The design requires reporting the aggregate across matrix runs but sets no limit on it. Planning should say whether the aggregate is report-only, with each execution still bound to ≤100 per host, or whether it has its own bound.
3. **Decision, baseline.** Before taking inventory, the plan should confirm that `1bdc156e…` is on `trunk` and is the revision the 15/554 node counts came from. The local branch's recorded parent (`4769d0b0`) is a different commit. This may just be trunk advancing, and the reconcile-to-current-trunk rule already covers drift.

Provider receipt identifies the Anthropic model as Claude Opus 5.5. Requested effort was high. This was a separate standalone reviewer session with no native peer-review protocol receipt. Raw provider receipt SHA-256 `4bd017e4e06a1073dbf6cc8eb8f0cddad9659f5eb2067ac04200452c1659dfcd`.
