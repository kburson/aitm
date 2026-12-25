Completeness: sentinel `END-1449-1454` is present. Review used only this packet.

**ACCEPT** head `3112184371a3b945c7c8c454237b5d9c4359fb5e`, tree `d6e795705aeca07f2cc73bc2338376b32dabf055`, base `015952247f60df364ec27e60d2c59425c1088642`.

Material findings: none.

**CI disposition:** approve routing only `packages/aitm-github/tests/test_status_repair.py` to the current Core lane, next to `test_projection_reader.py`. Legacy Core `ad86ece8` has no `projection_recovery`. The new test imports that module, so the legacy invocation must ignore this file and only this file. The candidate step sets `PYTHONPATH` to workspace Core and now runs the file. Existing ignores and the previous candidate list are otherwise unchanged, so earlier coverage stays. This is plan step 2. Packet CI for `github-provider` and Core is SUCCESS.

The diff stays inside the accepted boundary. `Live.prepare_send`, registration, Core, and signed receipt, authenticate, observe, and verified are unchanged. `_matches` still requires Backlog and does not read `updatedAt`. `read_status` shares the strict public-item checks, requests `updatedAt` through one fixed query edit, and accepts only a distinct pinned Dev or mapped Backlog pair with those exact names. Returned fields keep option ID, option name, Owner revision, and item `updatedAt` separate. A Dev body that raw comparison accepts still fails `verified`. The correct no-op never calls `records`.

The claim key is target repository, issue, project, item, field, and original publication. The stored digest covers scope, the full grant and binding, reader id, window, child SHA-256, prior option, name, and `updatedAt`, both option ids and names, and the exact Status SET. Window renewal and a changed prior version keep that key and hold, so a replaced pin cannot authorize another send. No claim plus pinned Backlog at the pinned version does not consume or send. No claim plus pinned Dev rechecks publication, prior, grant, expiry, writer, and exclusivity, consumes once, requires durable readback and a second prior read, rechecks, then sends once. A consumed claim is observe-only and requires Backlog with a new `updatedAt`. Drift, ambiguity, competitors, expiry, identity mismatch, native substitution, and digest conflict hold without a resend. Interruption after consume or a lost SET response leaves the claim in place. Evidence is one deterministic successor of the pinned tip; replay of that successor does not send; a later mismatch holds.

Tests cover those paths. The recorded replay shows zero sends when already correct, and one claim and one SET across exit 75, publish `8f0641902f1169ce626ac3572457afb3ca2cfcdd`, and replay. #1402 stays open.

Trusted verification should run on tree `d6e795705aeca07f2cc73bc2338376b32dabf055`.