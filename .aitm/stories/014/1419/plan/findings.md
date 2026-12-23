# #1419 · One local writer can order agents but cannot control outside PRs

2026-12-23 UTC · [Accepted protocol](2026-12-23-1419-landing.md) · [Local reproducer](cases.py.txt) · [Observed output](observed.txt)

**Keep the one-Mac writer as a coordination mechanism. Keep automatic landing disabled.** The experiment rules out relying on that writer alone if equivalent work can bypass it. The result is conditional on a modeled host, with no new live trial. [#1412](../../1412/plan/findings.md) observed the matching PR outcome for two existing PRs. This model deliberately reproduces that outcome. It cannot establish whether a new PR can enter the real repository in this interval.

## Reproduce

Use Python 3.13.9 with assertions enabled. From this directory run `python3 -IB cases.py.txt` and compare stdout with observed.txt. The script uses temporary SQLite databases and no network. The first run and separate interpreter replay matched byte for byte. SHA-256 script b11d4ad99ebdcc418f855fd99c292accfb8977b7dc5fe261c3329e5f026c76e7 and output 3e62e94f7fb0a8c486dd3e7977fa4e4260cb5a744807d1e0f6c80da752471f27. Assertions were written first. All connections close between operations. Loss means discarding the call result and reopening durable state. Normal and loss-after use the same recovery path. No power failure, storage rollback, process kill or timing claim.

## Results

- One repository, target, base, candidate and merge object define equivalence here. A and B differ in source name, PR identity and approval. The unique local row prevented B creation and reservation in all six states. A contending connection received SQLITE_BUSY. The model retains reservations permanently. It does not demonstrate safe reuse, migration or recovery from loss of the local database.
- A pre-existing twin, missing approval or failed CI prevented dispatch. Changed source, base or stop witness prevented the conditional update. Ref comparisons do not independently verify current PR designation, approval or CI. Review and CI changes after preflight were outside the test.
- A committed cancellation before dispatch prevented send. After durable sent, stop was pending. The prior operation could land once. Reopening after sent without a known outcome held the gate. Exact landed evidence verified A once. Drift held. Attempts to dispatch again never issued a second send. The simulation has one host delivery per issued send.
- The preflight-only control merged both. With the gate enabled, an independent synthetic actor inserted B after the final read without touching that gate. The same host update marked both merged. Recovery detected the mismatch and held after the write. The model cannot undo that outcome. It does not show unreviewed content landing.

## Recommendation for #1176

Use a common local writer for cooperating agents with an explicit pending-stop outcome and durable unknown state. Do not credit it as enforcement of a specific PR by GitHub. Before another trial, identify a host-enforced way to exclude equivalent PRs or bind the designated PR, current base, source, review, CI and stop together. A final read alone leaves the tested gap. An external actor includes any path outside the gate even if all agents follow instructions. Keep #1402 and native #1260 gated. No activation or production grant.
