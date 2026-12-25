# #1449 · Installed replay

25 December 2026 UTC from 08:02 to 08:21, about 19 minutes elapsed including document review waits. [Baseline](baseline.txt) on 015952247f60df364ec27e60d2c59425c1088642 folded #1437 child 2 and reproduced the live helper's manual repair hold on simulated pages. New isolated test collection first failed on the missing raw Status type. Candidate 3112184371a3b945c7c8c454237b5d9c4359fb5e passed 31 new cases, 685 installed provider tests, formatting, lint and external call guard. Core wheel identical to baseline, provider source compared byte for byte with installed modules.

[Wheel hashes](evidence/wheels.txt) · [Dependencies](evidence/packages.txt) · [Replay driver](evidence/proof.py) · [Phases](evidence/run.sh) · [Results and claim evidence](evidence/results.json) · [Checksums](evidence/SHA256SUMS)

## Reproduction boundary

Use Python 3.13.9, uv build --offline --package aitm-core --wheel and uv build --offline --wheel --no-sources packages/aitm-github. Install local wheels and pytest in a fresh environment. Use a fresh private scratch directory D, exact candidate W and the private #1437 fixture F. R is F/qualified/pre/root and H is 3e507f8bf7538b3b36c03f04513341c77f543fb7. Verify records.bundle with Git against the [original ledger](../../1437/plan/ledger.json) tip 5304e95b51a161a103947ea1e9456f2754accb1c. Use absolute paths. Source the phases script with iso running the installed interpreter -IB through macOS sandbox-exec deny network*, fresh HOME and TMPDIR, isolated PATH, GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1, GIT_ALLOW_PROTOCOL=file and GIT_TERMINAL_PROMPT=0. No hosted operation. Original bundle and fixture data remain private and unchanged.

Each replay store starts with a new proof ref at the actual child publication on its own disconnected copy. The trusted test operator reads the original binding and board steps 0–3, verifies the event digest and uses fresh synthetic authority. Writer 7, independent viewer 8, item I2. Prior Dev is deliberate. The separate no-op copy starts at Backlog. Item timestamps are synthetic. The strict independent reader checks the unchanged published Owner revision. No acknowledgement receipt path is used. SQLite synchronous FULL commits a unique claim before the one simulated request. Local Git update-ref compares the exact prior tip for an evidence-only child commit. Every load checks the parent, changed path and child bytes.

## Observed outcomes

- Correct Backlog yielded zero consumes and zero sends. Version drift, duplicate fields, missing authority and a competing writer held with no effect.
- One Dev to Backlog SET persisted. The process exited 75 before returning the reply. A fresh process read the matching claim and independently observed Backlog with changed updatedAt and unchanged Owner. It published 8f0641902f1169ce626ac3572457afb3ca2cfcdd and observed the same record again. Replay left that tip unchanged. Total one claim, one SET and zero resends.
- This proof requires cooperative single-writer exclusion, authoritative current reads, durable claim storage and a non-retrying transport. It proves neither remote atomicity nor hosted qualification. It does not release Core pending work or advance the child.
