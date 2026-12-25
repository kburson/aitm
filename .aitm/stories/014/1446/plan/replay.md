# Installed adoption preflight · #1446

25 December 2026 UTC. The [baseline](baseline.txt) includes two Core 0.1.0 installations. The selected wheel and the unchanged GitHub wheel matched 291 and 21 source files respectively under packages/{aitm-core,aitm-github}/src at d948ddf54473c4339650adbe1e22c1791306191a. The first isolated test collection failed because the adoption_launcher module did not exist. The final focused run with the existing self-adoption tests passed 16 checks. The locked run with file checks and category tests passed 106. Use the repo and tools/ci in PYTHONPATH for that test collection. An initial run without tools/ci could not resolve file_checks. Both changed Python files pass locked Ruff format and lint. The external-call guard passes against the full base SHA with five exact new sites.

## Real replay

Install the two [pinned wheels](../design/launcher.md) into fresh private uv environments with CPython 3.13.9 and uv pip install --offline --link-mode copy. Compare contents with the independently pinned checkout. From the trusted repository use the procedure in docs/learn/private-build.md. No PATH change, global install or hosted command. Each check uses empty inherited credentials, macOS network denial and no file writes except /dev/null. The caller alone captures output. A preliminary sandbox denied even /dev/null so Git failed check-ref-format. The check refused the resulting integrity error. A network-denied diagnostic control succeeded. The definitive runs below allow only the null device for writes.

| Input | Exit | Record |
|---|---:|---|
| Existing PATH venv 0edce47af26f, supplied by absolute root | 1 | [Stale payload inventory](evidence/stale.stderr) |
| Selected private root | 0 | [First receipt](evidence/first.json) |
| Same selected root again | 0 | [Repeat receipt](evidence/repeat.json) |
| Independent disposable installation before mutation | 0 | [Control receipt](evidence/control.json) |
| Append a comment to disposable aitm_core/cli/app.py | 1 | [Payload bytes](evidence/changed.stderr) |
| Then append a comment to disposable bin/aitm | 1 | [Launcher](evidence/launcher.stderr) |

All refusals produced empty stdout. The unit spy verifies dispatch does not run for these mismatch classes. Both positive receipts are byte-identical and the first receipt still matched its original digest after negative controls. The second location has a distinct location and launcher digest. Every success verified exactly one dry run against 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 and the accepted #1445 output digest. Zero external sends and no native writes in the checks. [Checksums](evidence/SHA256SUMS). This local selection gives no hosted authority.
