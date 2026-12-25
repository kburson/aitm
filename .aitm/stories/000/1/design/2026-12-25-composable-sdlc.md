# AITM product theme · Compose the workflow from small tools

Owner direction · 25 December 2026 · Product #1 · [Architecture](architecture.md) · [Recovery milestones](../../../014/1402/plan/2026-12-25-recovery.md)

A team should be able to use one AITM tool, connect several tools in a pipeline, or select a complete workflow. A change to the sequence should usually be a configuration change. The state machine organizes the work. Each step should make sense and be testable on its own.

## A requirement flowing through the system

Consider a requirement to reject an invalid estimate. Read the pinned requirement and the current model. A pure guard decides whether the estimate is valid. An action proposes a patch and test for the missing case. A separately authorized executor applies the patch to the selected worktree. Run the test on the resulting tree. Feed the result and reviewed revision into a delivery decision. Publish only verified facts to the corresponding backlog item.

A documentation team could replace the patch and test pair with an edit and link check. A team needing additional compliance review can insert another guard. Both keep the same evidence, authority and recovery semantics.

| Layer | Input and output | Independent check |
|---|---|---|
| Observe | A named source and revision yield a snapshot with provenance | Refuse incomplete, stale or foreign observations |
| Decide | Explicit inputs and policy yield pass, hold or a proposed change with reasons | Same inputs produce the same decision without network, implicit time or hidden writes |
| Act | An approved intent, target and prior value yield an effect receipt or an uncertain outcome | Replay has one logical effect. A lost reply triggers observation before any further send |
| Verify | Receipt plus an independent fresh observation yield a verified result or a hold | Reject a mismatched subject, revision, actor or digest |
| Compose | Workflow configuration binds typed results to guards, actions and transitions | Run two valid sequences with shared steps. Reject an incompatible connection before writing |

Keep decisions pure where practical. Supply time, identity and observations as inputs. Side effects belong at explicit boundaries. A command must distinguish local completion, pending publication, verified completion and refusal. Preserve the original operation identity across retries. Never promise an external service is atomic when it is not.

Keep the Git planning history authoritative. Project fields are derived views. Keep provider details in adapters. A guard can check a requirement, code model, test, review, delivery or recovery condition without knowing which agent produced the evidence. Expose versioned inputs, outputs and reasons so tools can be composed through the CLI or an API. Preserve existing invariants when teams add states and transitions. Reuse [#1238](https://github.com/kburson/aitm/issues/1238) and [#1438](https://github.com/kburson/aitm/issues/1438) for extension work.

## How to size and measure work

- An epic delivers one usable outcome from a real entry point. Demonstrate it alone and in the accumulated product. A list of components passing tests cannot substitute for that demonstration.
- One defect has a reproducible failure, a bounded change, one independent proof and a stopping condition. Record unrelated discoveries and return to the agreed test. Additional stories require owner approval.
- Record input and result digests, elapsed and active effort separately, sends, retries, verified effects, holds, and recovery time. Keep unknown costs unknown. Never store credentials in the evidence.
- Every story design and implementation plan requires its own Grok cross-provider review (XPR) and recorded acceptance of the exact revision before implementation. Every PR requires Grok XPR acceptance of its current head before merge. Recheck drift, CI and all other required reviews. An advisory chat is insufficient. [Review tool direction](2026-12-25-peer-review.md)

## Lessons from #1402

| What failed | How to catch it earlier |
|---|---|
| Components and a matching synthetic board passed without proving a live sequence | Test a deliberately wrong value, a dropped response and a restart. Keep simulated, hosted and real acceptance separate |
| A private fixture's policy was generalized to all GitHub integrations | Name the exact adapter, actor, resource and operation. Test visibility independently of permissions |
| Interfaces existed without a verified service behind them | Require the installed command to obtain a real observation and independently verifiable receipt before claiming integration |
| Bootstrap tracking wrote events the importer could not understand | Rehearse migration on actual planning data and compare blockers before and after backlog edits. Preserve original history |
| Identical version labels concealed incompatible launchers | Verify executable, imported files and callable interfaces against the selected build |
| Agents connected tools manually while adoption was inferred from the result | Record which actor invoked which path. Require native transition evidence and recovery for native credit |
| Integration and acceptance accumulated at the end | Demonstrate small vertical outcomes repeatedly. Stop when a proof fails, narrow the cause and retain the last working evidence |
| Investigation drifted into new frameworks, permissions and speculative stories | Inspect the working path first. Disprove reuse with one bounded test before proposing a change |
| Cleanup authority was obtained after provisioning | Pin identities, expiry, backup, abort and retirement authority before provisioning, including failed runs |
