# Independent source acceptance for #514

Grok 4.7 read-only review completed by `2026-12-10T12:32:59Z` in provider session `01a25fec-af90-7091-b89b-5dbf5e9f1cfe`.

Tested merge `2009bcfe8a6351dbe5637c7f561cceca06390665` and tree `09eadf597f93d2608f4bc5533755fece820b1042`. [Trusted CI verification](../pr-1139-initial-verifier.json) · [Core results](../pr-1139-initial-core.json)

I'll review PR #1139 against the exact tree, patch, verifier, Core selection, and the accepted JIT and pivot evidence, using only read-only file access.

**PASS**

Reviewed tree `09eadf597f93d2608f4bc5533755fece820b1042` (tested merge `2009bcfe8a6351dbe5637c7f561cceca06390665`, head `e28d29fc8ac3455f1cbc3b2b9b5e10b79410b50f`, base `7ff10939b2574a99b857e339d0ce70a608f6bbce`). The complete patch is test-only. No material spec or source findings.

The witness `packages/aitm-core/tests/integration/test_c101.py` and its fixture support match the accepted JIT and the pivot amendment:

- The installed CLI is the non-editable wheel `aitm`, and the MCP adapter is a separate `python -I` stdio process on that same interpreter, with fixture principal only in the launch environment.
- Protocol `2025-06-18` is bounded to one versioned `core.managed.pr.reconcile` tool. Discovery does not change the frontier. Pending and settled payloads match, including the original operation id. Refusals compare after dropping only a fresh diagnostic id, and cross-scope plus unauthorized-context calls leave no durable effect.
- The merge fault records one compare-and-swap receipt, then drops the ack and holds readback. The pending result keeps one C41 claim and one sent C83 marker. Reconciliation and both replays do not send again.
- The pre-claim installed expand trips with `second-expansion` and is restored. After verified delivery, expand stays put with `verified-delivery-mutation-fenced`. The PTY pivot is a typed `refused` with ordinary preflight evidence and an unchanged frontier. The separate `pivots.pivot` observation is `PreflightOutcome.BLOCKED` with that fence. Direct abandon returns `Verified delivery requires the dedicated closeout route.`
- The legacy `deliver --managed-intent` stays unavailable, with no host call and no claim. Closeout drops one real planning receive after the bare tip moves, masks readback, and one cold replay keeps the same sign-off, authored bytes, and a single receive.

`test_c100.py` only shares the existing ready and publish steps. C100 still passes review dispositions. `c100_host.py` and `c100_fixture.py` keep the merge fault and recovery mount off unless this witness arms them. No production source or dependency changes are in the patch.
