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

## Final independent Grok XPR, 2026-12-14

Same head and tree, input SHA256 e61ed6dbc2b5d198eebb0ed5f1c12228f39bcce0162a0cbca51e45f4e5018286. [Complete checks](checks.md).

**PASS for #515, #516, #517, and #518. No blocker. Public release is not approved.** Private publication under `~/.local/share/aitm/releases/aitm-tia/0.1.0` is a post-merge step and is not part of this gate.

The selector fails closed. Invalid or stale input yields mode `full` with an empty obligation list. Uncertainty, an unwitnessed affected path, or an empty closure yields mode `full` with the whole inventory. At the Core boundary those become baseline, not a narrowed command.

### #515 PASS
`packages/aitm-tia/src/aitm_tia/inputs.py` accepts only `aitm-tia/v1`, rejects duplicate keys, duplicate IDs, absolute and `..` paths, unknown owners, empty inventory, and a pin that is not the SHA-256 of the exact bytes. Two layouts are tested, including `src/cost.ts` → `cost spec`. There is no discovery, execution, or pytest assumption in this layer.

### #516 PASS
`selection.py` walks input → readers, then requires every affected path to be an owned path or a transitive dependency of one (`selection.py:47-52`). Mandatory IDs are unioned and emitted in inventory order (`selection.py:54-63`). The nine replays match the recorded probe modes and ID sets, including `leaf selected 20` and `clean selected 7`. The other seven stay full because the producer marked them uncertain.

### #517 PASS
`provider.py` reads only `AITM_TIA_EVIDENCE` and `AITM_TIA_SHA256`, and only an absolute path. A selected result must carry this capture’s request digest, base tree, and source tree (`provider.py:34-38`). Each obligation must be a captured `.py` path or node id (`provider.py:40-49`). Missing input returns `unavailable` so Core’s `on_unavailable` policy applies. Uncertain, stale, mismatched, and non-Python input returns baseline. Registration is lazy in `aitm_tia.extension`. The CLI and provider do not invoke a shell.

### #518 PASS (composition only)
`aitm-tia` 0.1.0 is a separate package, pinned to `aitm-core==0.1.0`. The new workflow is read-only (`contents: read`, `persist-credentials: false`), rebuilds private Core, checks `83e7037f…` and the requirements pin, installs the separately built TIA wheel, and runs the unit suite, installed discovery, and nine replays. The two filesystem allowlist rows are the real reads in `provider.choose` and `cli.main`. Core publish and hosted-wheel jobs are SKIPPED. Verifier receipt `status: pass` is for tree `ff9edee13c716b2bb66406ac76f5084241452d95`.

### Producer preconditions (not selector defects)
The digest does not prove the graph is complete. These stay the producer’s duty, and the safe response is uncertainty or a full result:

- Missing reader edges, missed dynamic imports, inventory drift, deleted obligations, and shared-conftest impact are not discovered here.
- The replay’s risk labels (`replay.py:33-42`) are predeclared #423 facts. `readers` is empty because those cases are not claims of a bounded graph.
- An identical tree with an empty change list may narrow to mandatory controls only. That is the producer asserting no change.
- Opaque IDs such as `cost spec` are valid advisory output. Core correctly refuses them unless they are captured Python obligations.

### Non-blocking notes
- `inputs.py:42` defaults a missing `schema` to `aitm-tia/v1`. A present wrong schema is rejected. Selection is unchanged.
- `test_core.py` case `"stale"` rewrites the request digest and re-pins the new bytes, so it exercises capture mismatch, not a bad pin. A bad pin still dies in `inputs.py:75-76` and becomes baseline.
- `replay.py:60-64` compares sorted IDs, so it does not lock inventory order. Order is implemented at `selection.py:60` and checked in `test_transitive_and_mandatory_in_inventory_order`.

No public upload is authorized by this review.

## Final disposition

Accepted by Codex for the reviewed tree. The pending Core gate passed on attempt 2. The schema observation is inaccurate. The installed model reports version as a required field with schema as its alias. The coverage notes describe separate checks as intended. Only the two exact filesystem calls and read-only workflow are admitted. No native review was submitted.
