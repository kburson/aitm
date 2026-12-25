# #1448 · Installed reader verification

25 December 2026 UTC, 07:24 through 07:39 including document reviews, about 15 minutes elapsed to replay. [Failing baseline](baseline.txt) on trunk 721d09fd50702ac5f7df43372734320aef3b369e. The existing writer helper accepted values from the wrong returned item. The initial new test collection failed with ModuleNotFoundError for aitm_github.projection_reader. Candidate e88a780c894cb1ee03d46357f359fcfb5d8dd7ea passed 51 new isolated cases and all 654 installed provider tests, Ruff checks, formatting and external call guard.

[Installed wheels](evidence/wheels.txt) · [Packages](evidence/packages.txt) · [Driver](evidence/replay.py) · [Redacted results](evidence/results.json) · [Evidence checksums](evidence/SHA256SUMS)

## Method

Use Python 3.13.9, uv build --offline --package aitm-core --wheel and uv build --offline --wheel --no-sources packages/aitm-github. Install both wheels with pytest into a fresh environment. The Core wheel matched the prior pin byte for byte. Use python -IB under macOS sandbox-exec with network denied, fresh HOME and TMPDIR, only required executable paths, GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1, GIT_ALLOW_PROTOCOL=file and GIT_TERMINAL_PROMPT=0. Check imports resolve inside the environment.

Prepare a fresh synthetic parent with the [#1447 fixture instructions](../../1447/plan/replay.md), its pinned wheels and setup, send and recover phases. Its one local simulated issue create is setup only. All subsequent operations use the candidate installation. Run the driver with absolute candidate packages/aitm-github/tests, the prepared fixture folder and each phase name. Capture the installed graduate resume binding using capture, returning no grant. It yielded exactly project-backlog for the published operation. The repository name and decimal namespace matched repository 42. The lifecycle was Backlog.

Generate separate disposable Ed25519 test keys named issuer and writer with ssh-keygen in the fixture. Set allowed to principal issuer followed by only the issuer public key. Run seed to prepare a populated response and independently computed receipt using the candidate test fixture, plus a signed incorrect digest and a writer signature. Mark evidence files read-only. Signatures use namespace aitm-1448. Never send the in-memory payloads. Keep private keys and raw identity material outside the record.

Run substituted, stale, missing, incomplete, writer, self, digest, accepted and recheck in separate processes. The reader has only a simulated viewer query, independent issuer authentication and read-only evidence. Assert the exact pending list, invocation counts, unchanged evidence hashes and unchanged records tip. No hosted or production access.

## Result

Substituted item, stale Owner revision, missing receipt, truncated field connection, writer-signed acknowledgement, writer as viewer and issuer-signed wrong digest each kept exactly the original pending action. One current signed match cleared it. A fresh stale view restored pending. All runs verified publication of issue 1 with unchanged tip 183022c95df849938ea3b399826a988f687da274. Six simulated queries, zero mutations, zero reader writes. No lifecycle changes. The operator must supply trustworthy current authorization, issuer verification and authenticated transport. A populated hosted read is still a separate milestone.
