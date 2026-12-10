# Independent #1146 broader feasibility evidence review

Claude session `38ce0f35-7946-4819-aa1d-57abda36e609`. Reviewed findings SHA-256 `74416f2641d624579eb4c530e49b7ecbc7df53d1dbbf07f9883c91a26e599773`. The delivery coordinator verified the matching data hash `de0e062d997caaf3c611463a3cc949e6ef16306240ef9cc722212f4a1d577777`, integration commit and Git tree. Both evidence files were published on planning in `75c6d8272a9b9fc170c45675f642d7edfe665ef9`.

## Review of the #1146 broader feasibility evidence

**Scope of this review.** I checked the timing evidence for internal consistency and against the gate wording. I did not authenticate the source. I had no shell, so I could not compute the SHA-256 of the `.md` and could not confirm that `74416f26…` matches. I also could not resolve head `dd6999d5…` or tree `09eadf59…`, and I could not inspect or rerun the disposable prototypes. Both evidence files are untracked in git, and the JSON has no hash. I did not assess any implementation, because none exists.

### 1. Does any measured candidate clear 150 ms?

**No standalone candidate clears it.** The gate in `core-design.md:658` is under 150 ms for `show`, `list` and `explain`, measured as the complete entrypoint with interpreter start included.

| Route | Best standalone median | Ratio to 150 ms |
| --- | ---: | ---: |
| `show` | 262.7 ms | 1.75× |
| `list` | 259.6 ms | 1.73× |
| `explain` | 411.9 ms | 2.75× |

- The md tables match the JSON. I recomputed the primed-worker medians (for example `show`: 109.2 ms) and the 2-of-10 `show` samples over 150 ms (169.5 and 273.1).
- The deferred-imports gain is within the noise of the control. Control `show` moved from 532.7 ms to 471.6 ms between runs, which is about 60 ms of drift. The `explain` improvement from deferred imports is only about 7 ms.
- The primed worker is the only condition with medians under 150 ms (109.2, 90.0 and 100.5 ms). It is not a pass, for these reasons:
  - The JSON marks it `diagnostic_only`, and the md says the same.
  - It covers one story and 10 samples per route.
  - `show` exceeded 150 ms in 2 of 10 samples. The gate does not say whether it applies to the median, a percentile or the maximum, and 10 samples cannot support a tail claim.
  - First use costs 453.4 ms (215.7 ms launch plus 237.7 ms first `explain`).
  - It is not the "warm index" condition the gate defines.
- The 63.7, 64.9 and 70.8 ms figures leave out the client and cannot count toward the gate. The design says explicitly not to subtract startup.

**Gaps in the evidence:**
- The md cites baseline start counts of 22 for `show` and 39 for `explain`. The JSON records only the prototype's 6 starts.
- The `git`-only and `python`-only modes appear in the JSON but not in the md table. That table shows only the `combined` mode.
- Standalone medians come from n=5.
- No phase breakdown is given for the standalone path (interpreter, imports, Git, evaluator).
- The `fresh_client_with_worker` block in the JSON, which is a different run from the primed one, is not discussed in the md.
- The 135 ms provisional checkpoint from the replan is not applied in the md. The primed medians would pass it, but `show` is close and has a long tail.

### 2. Work remaining before implementation or closure

- **Owner decision.** Choose between the worker and standalone paths, or both.
- **Source plan.** The md says the prototypes did not establish routing, Git policy or fault equivalence for a source delivery.
- **Reviewed correctness evidence:**
  - Unknown or pending guards.
  - Stale, relocated or missing worktrees.
  - Corrupted or stale index entries.
  - Symbolic and moved refs.
  - Concurrency.
- **Timing across the release corpus.** The current evidence is the one-story C49 fixture on a single host. The gate needs the declared release corpus and the supported host conditions.
- **Gates that remain in force:**
  - The 1 s local transition.
  - The 10 s eight-worker laptop unit suite.
  - Full guarded suites on every host.
  - Exact released-wheel qualification.
  - The hosted CI inventory.
- **A statistics rule.** Fix the sample size and the median or percentile definition before any pass claim.
- **Reproducibility.** Preserve the prototype patch, commands and raw per-run output, so the JSON can be tied to an authenticated source.

### 3. Does a primed per-installation worker for ordinary reads need a separate product-readiness decision?

**Yes.**
- The design describes lazy imports in a standalone entrypoint. A resident process adds a runtime component the design does not contemplate. It also redefines what "warm" means: a primed process rather than a warm index.
- The reviewer should not decide that reading of the gate. The owner should.

Items the decision would have to cover, most of which the md already lists:
- **Lifecycle:** launch, first-use cost, idle exit, upgrade and uninstall.
- **Recovery:** crashes, and fallback behavior. A fallback to the slow path would miss the gate by design.
- **Identity:** installation and extension identity.
- **Request isolation:** concurrent requests.
- **Freshness:** moved or stale refs. The prototype only showed that one moved-ref case reads correctly.
- **Local security:** socket permissions and same-user trust.
- **Hidden state:** state held in the process versus current temporary and committed state.
- **Hosts:** Windows and Linux behavior.
- **Resource cost:** an always-on process per installation.

The md already points the same way when it calls the worker "a possible next architecture if first-use cost and a ready-worker requirement are explicitly scoped."

### 4. Ways to continue within the unchanged gate

1. **Profile the standalone floor first.** A fresh client against a loaded worker costs about 84–100 ms, against about 64 ms for the loaded runtime alone. My inference is that interpreter and CLI startup cost only about 20–35 ms. If so, most of the 260–410 ms standalone figure is import graph, cold evaluator and Git starts. A per-phase breakdown, for example with `-X importtime`, would show whether 150 ms is reachable at all.
2. **Cut the import graph for fixed reads.** `show` and `list` should not need the evaluator. The md's own alternative is to share less of the startup dependency graph while preserving current evidence.
3. **Cut Git starts further.** Six starts remain. Fewer would need persistent or in-process object reads. The actual Git observations and the end-of-invocation ref fence must stay.
4. **Persist validated results on disk.** Key explain output by the exact refs and tree, and validate it at the ref fence. This stays stateless between processes. It needs correct invalidation, and it is a bigger change than the others.
5. **Rerun with a tighter protocol:** n of at least 20–30 per route, with a stated percentile and a control measured in the same session.
6. **Take the worker to the owner as a scoped decision.** Frame it as a separate readiness decision, not as a way to pass the current gate.

Neither the worker nor the standalone path has passed. The 150 ms, 1 s, 10 s, full-suite and release gates are all still open.
