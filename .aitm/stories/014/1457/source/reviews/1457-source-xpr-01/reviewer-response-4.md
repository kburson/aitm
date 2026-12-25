**ACCEPT** head `0a8d3ffc0531a5c9648ed030ab108d7a716ec41a` tree `9d3fb096d517082670a74907d81eab71cdf4f085` against base `de361838e013d515e5b03465ed770abb936ccf3c`.

Findings: none.

Segments 1–3 received (MARK-2, MARK-3, MARK-4). Sentinel `END-1462-0a8d3ffc0531a5c9648ed030ab108d7a716ec41a` confirmed.

**CI routing.** Correct. Only `test_configured.py` moves. It imports `projection_recovery` and calls `verified(..., issuer=)`, which legacy Core cannot load. The legacy provider pytest ignores that file. The candidate lane, with `PYTHONPATH` set to current Core source, is the only provider job that runs it. Core’s own named-issuer tests stay on Core CI. No other suite is retargeted.

**Review.** The named-namespace case runs only after the stored issuer equals the active installation issuer. It requires a GitHub backlog, the same repository, and the byte-exact namespace `github:` plus that owner/name, with `.` and `..` rejected and no normalization. Decimal namespace equality remains for every other issuer, including a missing issuer. Foreign names and `043` / `43` stay pending. Grant schema and the reader methods stay as they are.

The new ports take an injected destination and operator. They carry no credentials, default account, or live target. `Close` is an exact type, so the Project 24 path remains in place for every other host. The route requires the nine workflow fields by id and type. Owner revision stays off the board; the reader binds native publication, item, and Status version, including `updatedAt`. A changed timestamp keeps the projection pending. Unknown blocker text holds. Already-correct state still needs the signed receipt.

Each send checks a signed permit, expiry, actor, and prior digest, and consumes the claim only after that recheck. Status, closure, actual, coverage, cost, and disposition require exclusivity. Transport failure becomes observation-only. A consumed claim is not sent again. An applied effect can be recovered from the signed reader after a dropped reply and a new object. Clearing the claim without a matching issue stays uncertain. The projection reader rebuilds the original membership and Backlog status digests, checks fresh GitHub identity, and writes nothing. Incomplete pages, stale grants, and mismatched acknowledgements stay pending.

This accepts the installed ports. The owner-selected end-to-end rehearsal remains open under #1457.