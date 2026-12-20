# #1360 · Private check execution and replay

[Approved plan](https://github.com/kburson/aitm/blob/969e5548f47719b40cfb3376c0061de2074c03d9/.aitm/stories/013/1356/plan/implementation.md) · [PR #1367](https://github.com/kburson/aitm/pull/1367) · [Integrated trunk](https://github.com/kburson/aitm/commit/b516a291b08de976a2265ad385f5623fbe738798)

**Passed for local advisory checks.** This exercise used separate disposable journals, a synthetic story identity and the real locked Core unit selection. No production enrollment, live #1239 attempt, reused acknowledgement or hosted activation.

## Verification

- Baseline 5,050 Core units. First test failed at the missing runner import. Final 5,079 passed including 29 new cases. Core lint and formatting, local-check types and external-call inventory passed. The shared verification process exposes the launch arguments recorded by Popen. Its seven type diagnostics matched the base after removing line offsets.
- Grok 4.7 accepted independent SAR and XPR on ab3c23743931aa7972c96d4a09e6f7311fa5c1a2. The reviewer received the code, tests and candidate installed rehearsal. Private receipt SHA-256 c9a7750997dca863e1735450d722793b63b203126f48651b95ed270b53214167.
- [Final checks](checks.json) show 29 passes and 5 skips. [Trusted verification](verified.json) matched tree 49f6c40a4156ea82ba4fd3cbaaabfadc19b1f48d. Both parents matched b765f986536433d66083cbbf339ed52d9ee975a9 and ab3c23743931aa7972c96d4a09e6f7311fa5c1a2. [Six trunk workflows](trunk-jobs.json) passed. All six wheel digests reproduced. Candidate and merge manifest SHA-256 were 49b968edb3e9cfebacce561a7dfbeeb72c8eabe50d8f8b9f662e07e91c3552a9 and 0f36873272ed438f86cd786b47d76e0bc39173c5ff75f32ebf42dc7c2beee4b3.

## Installed evidence

Each build ran outside the source tree with isolated Python. The harness independently constructed expected digests from a clean detached checkout, reviewed fixed command and outcome, environment allowlist, snapshot and pinned executable and dependency bytes. A private environment was prepared offline from the lock. Each build used new evidence and pins.

The in-process identity comparison passed. The real Core child exited zero with 5,079 passing cases in its disposable pytest report. An audit hook observed the fixed arguments, working directory, separate HOME and offline environment. Reader credential canaries were absent. The child HOME was removed. Refs, checkout status, anchor presence and CLI configuration metadata matched before and after the exercise.

A second process returned the same two evidence digests without executing the command again. Journal and enrollment bytes and modification times were unchanged. Modified challenge and outcome were refused. In separate temporary stores, installed process doubles rejected stale expectations, a no-op and a substitute command with matching output. Interrupted claims held. Failure replay stayed failed and a new cycle required a new launch and challenge.

## Limits

An execution digest records local consistency under trust in the selected operator, machine and reviewed code. It cannot establish independent attestation, detect every transient input change or survive coordinated rollback of both storage files. Neither result grants workflow credit, authorizes delivery nor proves the export. Fresh hosted observations and CLI wiring remain #1361. End-to-end qualification remains #1362.

Manual signoff at 2026-12-20T15:56:14Z. Actual 0.3214 hours is partial elapsed status reconstruction from Dev at 2026-12-20T15:36:57Z, including waits. [Agent cost](agent-cost.md). #1356 remains open. #1361 and #1362 remain in Backlog.
