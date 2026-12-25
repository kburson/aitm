# #1447 installed qualification · 25 December 2026 UTC

At 05:52, 19 minutes elapsed since intake including reviews. [Private baseline](baseline.txt) failed both public shapes. Candidate f25aa04c770e82e90dcb47c6a034232768325c41 on trunk 2e44bea8fac4004538df67af75165fa7d4291ba1. First isolated test collection failed with ModuleNotFoundError for aitm_github.pilot_draft. Final installed provider suite passed 603 tests including 37 isolated port cases. Ruff checks and external call guard passed. [Wheel pins](evidence/wheels.txt) · [dependencies](evidence/packages.txt) · [evidence inventory](evidence/SHA256SUMS).

## Disconnected replay

Build Core via uv build --offline --package aitm-core --wheel and GitHub via uv build --offline --wheel --no-sources packages/aitm-github. Install both local wheels and pytest in an empty Python 3.13.9 environment. Installed GitHub modules compared byte for byte to source. Use fresh private HOME and TMPDIR, empty environment except executable paths and Git isolation (GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1, GIT_ALLOW_PROTOCOL=file, GIT_TERMINAL_PROMPT=0). All setup, replay and provider tests ran under macOS sandbox-exec with network denied and python -IB. No live pilot calls.

Run [setup.py](evidence/setup.py) with adjacent ignore file, absolute candidate packages/aitm-core directory and a fresh absent fixture path. The setup pins the reference policy and workflow, checks the synthetic substitutions and creates a draft in local Git. Run [phase.py](evidence/phase.py) with absolute candidate packages/aitm-github/tests, fixture path and phase. The test helpers supply fake responses. CLI and issuer load from wheels. Each phase starts a new process. Policy and approval digests, mutable remote tips and counts are in the phase files. Fixture time is injected. The operator checks exact published reservation and generation-one claim against the local records branch. SQLite synchronous FULL commits a unique semantic key and binding before transport.

| Phase | Result | Cumulative transport creates |
|---|---|---:|
| [foreign](evidence/foreign.json), [expired](evidence/expired.json), [visibility](evidence/visibility.json), [unrelated](evidence/unrelated.json) | Independent fresh fixtures, no issued identity or consumed operator claim | 0 each |
| [send](evidence/send.json) | Persist issue 1, drop reply, exit 5 pending | 1 |
| [hidden](evidence/hidden.json) | No visible row, unchanged publication tip | 1 |
| [duplicate](evidence/duplicate.json) | Two matching views, unchanged tip | 1 |
| [recover](evidence/recover.json) | Exact list and detail, exit 0, verified publication of issue 1 | 1 |

[Redacted claim and receipt](evidence/claim.json). One synthetic parent, one durable consume, zero resends. No child, adoption, hosted corroboration or cutover. Runtime tokens and private fixture storage excluded.
