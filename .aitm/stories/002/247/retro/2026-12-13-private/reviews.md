# Independent source reviews

## sar

Review input SHA-256 `9641d235f6e403cc7d7a218ea188346ccab149702332e1a3e5a9abaae1af1756`.

[22:25:27]
**Overall: FAIL.** Five items pass; the CI changes, policy additions, #250, #251 and #256 each have a defect to fix before acceptance.

| Item | Result |
|---|---|
| #249 V01 | PASS |
| #248 V02 | PASS |
| #250 V03a/b/c | FAIL |
| #251 V04 | FAIL |
| #252 V05 | PASS |
| #253 V06 | PASS |
| #254 V07 | PASS |
| #255 V08 | PASS |
| #256 V09 (`viewer.yml`) | FAIL |
| CI control changes | FAIL |
| Policy additions | FAIL |
| Privacy | PASS |

**Material defects**

1. **CI lane wiring (CI, V03c)**
   - `web/package.json` still has `"test": "node --test tests/*.mjs"` and no eslint, typescript-eslint, vitest, `@vitest/coverage-v8` or jsdom devDependencies. The tests import `vitest`, so they cannot run under `node --test`, and `npm ci` needs the lockfile. The wired `package.json` and lock must be in the reviewed aggregate.
   - Running `coverage.mjs` in parallel with `vitest run --coverage` is a race. It reads `coverage/coverage-summary.json`, which vitest writes, and the directory is gitignored, so it can pass on a stale file or fail on a missing one. Run it after vitest.
2. **Policy additions**
   - The diff changes no policy or allowlist file, so the ten listed `Site` fingerprints are not recorded anywhere I can verify. I cannot recompute them from the supplied material.
   - These paths have no listed site: `preview.py` `_publish`, `_verify` and `_prior` (`TemporaryDirectory(dir=channel)`, `rename`, `iterdir`, `exists`), `local.snapshot` (`TemporaryDirectory`) and `server.serve` (`webbrowser.open`). Confirm they are outside the guard's families or add them.
3. **V04 lane order (`app.ts`, `order` array)**
   - It lists `ready` and `develop`, which are not Core states. The real states `refine`, `design`, `ready-for-plan`, `plan`, `ready-for-dev` and `test` get index -1 and sort before `backlog`. Real local boards will show lanes in the wrong order.
   - Demo data only uses `backlog`, `dev`, `review` and `done`, so no test catches it. Use the Core `STATES` order (`local.py`) and add a test with real states.
4. **V03b extension discovery and enablement untested (`test_viewer.py::test_cli`)**
   - It calls `extension().cli_factory()` directly. Nothing exercises entry-point discovery, explicit enablement, or `aitm viewer` through Core. The spec requires a verified extension discovery and enablement.
   - Whether the single-command Typer app mounts as `aitm viewer` or `aitm viewer viewer` is untested.
   - Restart freshness and same-pin repeat equality are not covered either.
5. **V03a read path untested (`local.py`)**
   - `read()` and the success path of `snapshot()` are never run. Tests only cover `project`, `suggestion` and `approvals`.
   - `history.events` is tested only for the graduation event. The `core.state.changed` branch, the `from_state` mismatch rejection and non-monotonic timestamps are untested.
6. **`pyproject.toml`**: `typer` is imported directly in `cli.py` but not declared. It arrives only transitively through Core, and CI installs the wheel with `--no-deps`.
7. **V09 (`viewer.yml`, last step)**: `pytest==9.2.0` and its transitive dependencies are installed without hashes, in a workflow whose Core install is hash-locked. Pin them by hash or record the exception.
8. **`generate.py` digest**: `EXPECTED=763c5b…` uses compact-separator serialization. It is a different digest from the approved IndexRow digest `4c900d…` used in `local.py`, so it cannot be traced to the approved pin. Reuse the approved digest and serialization.
9. **`docs/ci.md`**: it records the file-checks TypeScript lane but does not mention the new `viewer.yml` workflow.

**Non-blocking**
- `smoke.mjs` checks keyboard and narrow layouts only for the viewer. For `preview.html` it checks content and hashes only, so V02's keyboard and narrow verification needs manual evidence.
- `preview_io.run_reader` (the isolation flags) has no direct test; it is covered only by the coordinator's replays.
- The `requirements.txt` hash `0bd9a529…` does not appear in the supplied planning text. Confirm it against `docs/release/core-m1.md`.

**Privacy: no leaks found.**
- Local mode emits only operator-approved titles, reciprocal in-scope edges, and typed `at`/`state`/`kind` events. Metrics and evidence are empty and Discuss is an exact-match string.
- Failures collapse to a generic unavailable view.
- The approve regex rejects paths and newlines.
- The preview projection is allow-listed and its tests include canaries.

## sar2

Review input SHA-256 `1c5fdc3c76891fc3ba9e5a439f57fed3bc2337d331ef0e9cfdf301d2aa2ed779`.

[22:29:56]
**Overall: FAIL.** One CI-control defect blocks acceptance. All ten stories pass.

| Item | Verdict |
|---|---|
| #249 V01 | PASS |
| #248 V02 | PASS |
| #250 V03a, V03b, V03c | PASS |
| #251 V04 | PASS |
| #252 V05 | PASS |
| #253 V06 | PASS |
| #254 V07 | PASS |
| #255 V08 | PASS |
| #256 V09 | PASS |
| CI controls | **FAIL** |
| Overall | **FAIL** |

**Blocking finding**

1. **Permission count mismatch (`tools/ci/external_call_policy.json` additions).**
   - The brief says ten added sites, but the diff lists eleven rows.
   - The first row is `tools/ci/core_release.py` `write_manifest` (filesystem). That file is not in the supplied source, and it is not part of #247's viewer or preview scope.
   - The guard in `external_call_policy.py` (`main`) fails on any runner row with no matching site. A duplicate of an existing grant would therefore also fail the guard.
   - That contradicts the "guard passed" statement, and I can't tell which of the two is wrong.
   - The remaining ten match what I derived from the scanner rules:
     - `server.assets`: 3 `read_bytes` calls.
     - `locked_channel`: `mkdir`, `os.open` and `fcntl.flock`.
     - `locked_channel.recheck`: `os.fstat`.
     - `run_reader`: 2 `write_bytes`/`mkdir` filesystem sites and 1 `subprocess.run` process site.
   - To fix, either drop the `core_release` row or supply its source and justification, and rerun the guard.
   - I did not check the fingerprints, because they depend on AST dumps. I'm relying on your guard run for them.
   - I found no unlisted sites. `preview.py`, `preview_data.py`, `local.py`, `history.py` and the rest of `server.py` contain none the scanner matches.

**Prior findings now cleared**
- `package.json` carries exact-pinned eslint, typescript-eslint, vitest, coverage-v8 and jsdom.
- The `test` script runs sequentially, so `coverage.mjs` runs after vitest.
- Coverage of 300/313 lines (95.8%) clears the 90% floor.
- The `app.ts` lane order is the Core order, and `tests/app.mjs` covers it.
- `typer` is declared.
- `generate.py` and `local.py` use the same digest `4c900d…` and the same serialization.
- `docs/ci.md` describes the viewer workflow.
- The installed-route enablement test and the state-change history tests exist.
- The `snapshot()` repeat-and-restart test exists.

**Non-blocking**
- **npm lock:** the diff contains only the digest `7d6720d2…` and the origin `registry.npmjs.org`. Nothing labels the digest's algorithm or subject, and the lock file itself wasn't supplied. I can't check resolved versions or integrity against the exact pins in `package.json`. The origins are clean.
- **Unhashed pytest:** `pytest==9.2.0` installs without hashes (`viewer.yml`, last install step). The runner is read-only with no credentials, and `docs/ci.md` discloses it.
- **TypeScript lane not enforced by the guard:** the `file_checks.py` exemption only prints "viewer checks required". Removing the `ci.yml` step would not trip anything.
- **Typer pin:** `typer==0.29.3` must agree with Core's `requirements.txt`. `uv pip check` in CI covers this.
- **CI results:** I did not check the CI run or the claimed test counts (51 passed, 16 TS tests). They are reported separately.

**Verified against the amended plan**
- **Server:** it binds `127.0.0.1` on an ephemeral port, with an unpredictable path and exact Host. Origin and `Sec-Fetch-Site` are checked, and query strings, mutation methods, CORS and framing are rejected. Only fixed routes are served.
- **Browser:** it uses text nodes only and has no runtime framework or remote dependency.
- **Local view:** it emits only operator-approved IDs and titles and reciprocal in-scope edges. Excluded parents show a held flag without revealing the ID. Discuss is exact-match only.
- **History:** event logs are checked against the same tree and the current state. Anything that doesn't fit returns empty.
- **Preview:** the reader is isolated and its modules are digest-checked before they are written. Output is oracle-hashed, and verification is bound to the retained record. Publication is locked, with lineage and replay rules.
- **Workflow:** it has read-only permissions, pinned actions, a pinned `ad86ece8…` checkout, both hash pins, no upload and no credentials.

## sar3

Review input SHA-256 `3f6471cc8e9106e8ff34e6fabbb261046c60487ef64d8acf4ee49af0ad0e65a4`.

[22:30:33]
**Overall: PASS.** This tree passes, and I'm carrying forward the earlier acceptance of all ten stories.

**core_release adjudication: cleared, not a new grant.**
- In the full diff, the `core_release.py` `write_manifest` row is a `-`/`+` pair with an identical site, fingerprint and reason. Only the trailing comma changed.
- The hunk header `-53,3 +53,13` gives a net of +10 rows, and the parsed counts go from 51 to 61.
- The ten added rows are `assets` ×3, `locked_channel` ×3, `locked_channel.recheck` ×1 and `run_reader` ×3. The earlier "eleven" came from the +-only packet.
- The base runner permissions and adapters are identical, and the guard exit 0 means an exact multiset match. The excerpt shows no stale-entry output.

**npm lock: pins match.**
- The lock root `devDependencies` equal `package.json` exactly.
- The resolved versions are `coverage-v8` and `vitest` 4.1.12, `eslint` 9.39.5, `jsdom` 27.4.0, `playwright-core` 1.61.1, `typescript` 5.9.3 and `typescript-eslint` 8.75.0.
- The `@vitest/*` and `@typescript-eslint/*` companions are on matching versions.
- Every entry I inspected uses `registry.npmjs.org` with sha512 integrity, and `npm ci` is consistent with the lock.

**CI controls:** all pass, with residual items that don't block acceptance.
- `ci.yml` runs `npm ci --ignore-scripts` and `npm test`.
- `viewer.yml` has read-only permissions, pinned action SHAs, a pinned Core checkout, both hash checks and no uploads.
- The `file_checks.py` exemption only prints a message, so removing the `ci.yml` step would not fail anything.
- `pytest==9.2.0` installs without hashes, and `docs/ci.md` discloses that.

## sar4

Review input SHA-256 `55c08988e4631de3a7600d2b17aeb0e84f68549dfa830a8ffc98df5487dae0a6`.

[22:31:51]
**Overall: PASS** on `b1e3645fe8849536ba1f4648e59c22fc4a8c6211` / `cdf4dd794e9820297e45569ffb32b191af678aa7`. I'm carrying forward the prior accepted parts, since this diff only appends catalog rows.

- **Count:** +17 rows in the first hunk and +1 in the second, which is 18. They match the tests in the source: `BundleTests` 4, `PublisherTests` 5, `ProjectionTests` 8, and one `file_checks` test.
- **Classifications:**
  - `BundleTests` and `ProjectionTests` are fast-unit. They use only mocks, patches and in-memory data.
  - `PublisherTests` is local-integration. It uses a real temp directory, atomic pointer writes and threads.
  - The `file_checks` test is fast-unit. I couldn't read the `checkout` fixture. If it spawns a subprocess, local-integration would fit better, but this doesn't block acceptance.
- **Gate weakening:** none. The diff only adds rows, with no deletions or reclassifications of existing rows.
