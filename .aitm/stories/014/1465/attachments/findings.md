# Minimum controls for one installed delivery

Investigation for [#1465](https://github.com/kburson/aitm/issues/1465). No change to the accepted design or operational authority. Evidence uses trunk `472dea82899fd2ee66372bb458ecd3c8c243555a`, planning `d601181ce03aac802e6b1f5e646f737290b09d23` and the local #1458 activation proposal. Any new tracking record changes the migration input. Refresh it at qualification.

## Trust and failure boundaries

The [product requirements](../../../000/1/design/product-requirements.md) let the installer control configuration, identities and workflow. The [composition model](../../../000/1/design/2026-12-25-composable-sdlc.md) separates observation, decision, effect and verification. GitHub permissions limit what an account can do. They do not tell AITM which of several accessible projects the user intended, whether a request timed out after succeeding or whether another writer changed a field.

Assume the owner controls the machine and selects trusted installer and review inputs. Do not trust arbitrary candidate code with credentials, an editable Project value as proof of delivery or a successful transport return as proof of final state. Two accounts on one machine cannot protect against a compromised machine. The MVP need not solve hostile administrator isolation. Stop if the accepted independent roles cannot be established.

| Failure | Minimum response | Simplification and limit |
| --- | --- | --- |
| Wrong repository, Project, actor or grant | Check configured IDs, refs, policy, allowed operation, expiry and effective permission. Keep the primary selected and use the separate read-only bot for observation. | Reuse user-selected account configuration. No account switching, bot writes, vendor identities, pilot list or credential store. |
| Lost reply creates a duplicate | Persist operation, prior, request and claim before dispatch. Reconcile by a fresh independent read after restart. Hold ambiguous outcomes. | One durable journal shared by the authorized invocations suffices for a single controlled installation. No queue or fleet coordinator. |
| Two writers overwrite a Project field | Prefer a conditional change. Otherwise use a separately approved bounded window for specified derived fields, pause known writers, compare immediately, read back and audit after publication. | A local lock cannot stop a human edit. A race can still lose data. Stop on uncertain ownership. No general Project lock or authorization from this spike. |
| Missing Size or Estimate | Verify native values and item identity. Skip equal values and stop on conflicts. Only initialize absent values with separate approval, up to four writes for the pair. | Reuse the installed GraphQL primitive under the same checks. The rehearsal hardcoded fixture subjects and forced an interruption. No manual repair or general field editor. |
| False delivery | Independently verify the exact landed PR, CI, native receipts, published history, all 14 configured checks and terminal validation per subject. Require current child proof before parent close. | One useful parent and one child. No second cycle, hosted throwaway pilot, automated PR system or write to dependency relationships. |
| History loss or incompatible writers | Recheck current inventory and reservations, prove restore on copies, pause writers, publish at expected tip and verify before resuming. | Restrict the freeze to the migration window. Keep recovery and publication separate from ordinary issue edits. |

## Why removing a policy sentence saves little

[Original acceptance](../../1402/story.md) and the [adoption design](../../1402/design/adoption.md) require signed evidence. [The delivery plan](../../1455/plan/delivery.md) requires scoped authority and signed observations. These are requirements for this adoption, not universal defaults for all AITM users. The [installed Route](https://github.com/kburson/aitm/blob/472dea82899fd2ee66372bb458ecd3c8c243555a/packages/aitm-github/src/aitm_github/configured.py#L251-L438) verifies a fresh signed observation and an expiring signature bound to each effect. Account authentication alone cannot satisfy it. Replacing those checks with a single signed outcome requires an explicit amendment, changed code, negative tests and renewed reviews. A stub that always returns success would invalidate the evidence.

The reviewed wheels matched all 320 installed Python files and trunk in the preceding feasibility check. The selected provider has no bound production session. The default launcher points to an older build. The active installation descriptor was absent in the inspected checkout. The provider supplies issue, link, Project, recovery and close operations. It delegates exchange, authority, observation and durable claims to an [operator interface](https://github.com/kburson/aitm/blob/472dea82899fd2ee66372bb458ecd3c8c243555a/packages/aitm-github/src/aitm_github/configured.py#L189-L215). No reviewed production implementation was found in the inspected sources or local examples. A private external implementation could change the estimate.

## Reading the independent assessment

Codex asked Grok 4.7 High directly, with tools, memory and delegation disabled. This is advisory research. Neither session accepts a design, a plan, a PR, a deployment or an evidence package. Response hashes, usage and input hashes are retained here. Raw transport records and input bundles containing unpublished drafts stay local.

[First assessment](reviewer-response-1.md) · [Usage and hashes](run-1.json)

The first pass correctly retained scoped authority, independent verification and recovery. Three corrections affect the critical path.

1. The [configured Close path](https://github.com/kburson/aitm/blob/472dea82899fd2ee66372bb458ecd3c8c243555a/packages/aitm-github/src/aitm_github/adoption.py#L230-L242) returns before the legacy pilot restrictions. The [disposable host](https://github.com/kburson/aitm/blob/472dea82899fd2ee66372bb458ecd3c8c243555a/packages/aitm-github/src/aitm_github/host.py) raises when unbound. The legacy names conflict with the blank-slate architecture, but deleting that code is outside this delivery unless the configured path actually invokes it. Verify refusal on missing session. Do not enable the pilot.
2. The planned parent and leaf do not exist. A pre-activation read cannot prove their Size and Estimate. Allow for the missing-value case and test on copies. Even a successful diagnostic cannot replace a production connection.
3. Twenty rounds is a limit for each separate review. Stop at acceptance. Count direct review of each changed design, plan, PR head and results, retain CI and independent gates, and skip repeat review of unchanged artifacts. Keep the historical witness in the estimate given [the prior replay](../../1456/plan/approval-a/results.md). Re-evaluate only on the frozen inventory.

[Reconciliation](reviewer-response-2.md) · [Usage and hashes](run-2.json)

## Smallest implementation boundary

Use one reviewed local entry point that supplies the installed Core issuers, reader and authenticated lifecycle session. Keep the production coordinator separate from submitted story code. Read the destination and field mappings from installation configuration. Use existing Git and GitHub account mechanisms and independently controlled signers if available. Reuse the supported provider calls. Prove the first create, its uncertain response and recovery on disconnected copies before wiring the rest. Do not start a signing service, multi-machine locking system or workflow redesign.

The first stop is failure to demonstrate that the configured writer cannot forge reader evidence, authority is scoped and durable or competing writers can be paused for the required effects. No external connection is assumed. If owner-managed signing or writer controls are unavailable, stop before activation and return that specific gap. No implicit budget for replacement infrastructure.

## Decision and remaining effort

Retain the existing signatures for this delivery. They can be policy choices in other installations. A read-only GitHub login authenticates requests but does not provide independently signed AITM evidence. No saving from deleting signatures has been demonstrated. Grok estimates 3–5 extra hours to change and re-review those contracts. This is an alternative, excluded from the estimate.

Grok's revised 23.1–32.5 active hours includes 0.6–1.0 for a non-Close pilot route. I exclude that change. Use configured IssueHost, Board and Close only. Carry missing-session refusal tests in the entry work. If any required send actually reaches a pilot-only path, stop and show the trace. Do not remove its safety check. I assume no outside operator is supplied, without claiming none exists anywhere.

| Remaining work | Active agent-hours |
| --- | ---: |
| One installed entry point for issuance, linking, lifecycle, publication, merge evidence and closure, including disconnected tests | 6.0–8.0 |
| Local account transport, trusted signed observations, permit checks, durable claims, reconciliation and writer controls with tests | 5.5–7.0 |
| Two missing-field cases and tests, with no live field authority | 1.0–1.4 |
| Direct Grok 4.7 High reviews of revised design, plan, one integrated PR head and results | 1.6–2.4 |
| **Connection subtotal** | **14.1–18.8** |
| Read-only qualification | 1.5–2.1 |
| History, restore, migration and activation including applicable PR gates | 3.6–5.2 |
| Real Blocked-By preview, leaf, parent and aggregate verification | 3.3–5.4 |
| **Through #1402** | **22.5–31.5** |

This uses one scoped implementation PR instead of three component PRs, allocating the four review slots to design, plan, exact head and results. It assumes reuse of the existing installed APIs, test harnesses, signer facilities and standard checks. The plan includes tests and ordinary review effort. It excludes waiting for CI, signatures or approvals, any new infrastructure, and rework after a failed gate. The low end is a clean-path estimate, not a guarantee. The previous 17-hour connection estimate lies within this range.

No implementation budget follows. The current #1458 four-hour stop is inadequate. First obtain a bounded budget decision for the connection and renewed artifact reviews. Keep read-only qualification, actual writer pause and recovery, applicable PRs, migration, resumption and the real pair under their own specific authorizations. Existing R and W discussions do not permit writes. No #1458 state change, automatic closure or additional dependency.
