# Off-platform independent source review

## Initial Grok SAR, 2026-12-14

Input SHA256 86fa25a7d137ee3a0338e852f13e66b2f79335f6dee90f13a31e86cf9606f903 on 979e2f4ace760a355fff89dbdff94b6c66c71dd9.

**Overall: FAIL to land.** The four source children have no blocker-level selector defect. Landing is still blocked because the Core composition jobs in the supplied run are not finished. This is not a public-release approval. Private publication is a post-merge step and is not in this diff.

| Child | Verdict | Evidence |
|---|---|---|
| #515 inputs | **PASS** | Strict `aitm-tia/v1` object, unique IDs, relative paths, pins, both layouts. |
| #516 closure | **PASS** | Fail-closed reverse closure; empty obligations only when the document is not trusted. |
| #517 Core boundary | **PASS** | Advisory CLI and lazy entry point; digest, trees, and captured Python IDs checked before narrowing. |
| #518 composition | **FAIL** | Source package and read-only workflow match the pre-merge slice. The required Core CI gate is still open. |

### Selector behavior

Trusted-producer preconditions, not selector bugs: the pin does not prove the graph is complete. Missing edges, dynamic imports, inventory drift, and “obligations removed” are full baseline only when the producer sets `uncertainty` or the bounded-witness check fails. `replay.py` correctly refuses a partial list for the seven safety cases by injecting those labels, and it compares the result to the probe. `readers` is always `{}` there, so those nine receipts do not exercise multi-hop closure. One-hop closure is enforced in `selection.py` and covered by `tests/test_selection.py`.

`closure` plus the reverse walk from owner keys is fail-closed. An affected path with no path to an owned file becomes `unbounded dependency` and mode `full`, not a shorter ID list. Invalid or stale bytes return mode `full` with `obligations == ()` (`selection.py` 35–38). `UnicodeDecodeError` is a `ValueError`, so it is inside that handler. After a successful parse, uncertainty, empty selection, and an unbounded witness return the whole inventory with mode `full` (`selection.py` 44–61). Core never turns that into a narrowed command: `provider.py` 31–32 always maps `full` to baseline.

### #517 boundary

`provider.py` 15–17: missing env or a non-absolute path is `unavailable` (Core policy). A stale pin or uncertain file is baseline. `provider.py` 33–38 requires the evidence request digest and both tree IDs to match the live capture. `provider.py` 40–49 accepts only captured `.py` paths or node IDs and rejects the whole decision if any ID fails. No shell call on this path. `installed.py` 47 uses an argv array.

Non-blocking test gap: `tests/test_core.py` 108–116, case `stale`, rewrites the request digest and then sets the pin to the new bytes. That is a request mismatch, which is still required, and it does expect baseline. A mismatched pin with otherwise valid evidence is tested in `tests/test_selection.py` 36–39, not through C95.

### #518 gate

Workflow permissions are `contents: read`. Core is rebuilt from pinned `ad86ece8…` and checked against `83e7037f…` plus the requirements pin. The TIA wheel hash is printed, not frozen, which is appropriate for a head build. The declared wheel `d646b2c4…` is an observation, not a pre-merge constant. Both filesystem allowlist rows are present for `provider.choose` and `cli.main`. Their hashes were not recomputed.

Non-blocking hardening: `.github/workflows/tia.yml` 43–48, the receipts checkout, does not set `persist-credentials: false`. The other two checkouts do. The job token is still read-only.

Blocker for landing, not a source line: the supplied run still has Core tests, containment, installed-wheel, coverage, and wheel-artifact jobs `IN_PROGRESS`. `tia` itself is `SUCCESS`. Hosted publish and released-wheel jobs are `SKIPPED`. The private release directory, replacement refusal, and read-back of `~/.local/share/aitm/releases/aitm-tia/0.1.0` are specified to follow a verified landing and are not approved here.

## Disposition

Retain Test pending the full Core run. No source defect required rework. The checkout observation is incorrect. Line 48 already disables credential persistence. Stale pin and mismatched request are separate checks at the portable and Core boundaries. The [trusted verifier](verified.json) passed for the exact tree after source inspection. The [private TIA job](https://github.com/kburson/aitm/actions/runs/49294149397) matched the [local wheel and fixture outcomes](local.txt).
