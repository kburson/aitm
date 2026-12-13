# #1170 implementation and verification plan

[Requirements and command inventory](../../../006/694/plan/2026-12-13-git-operations.md#field-repairs-in-a-working-project) · [GitHub story](https://github.com/kburson/aitm/issues/1170)

Codex owns delivery and closeout. Target trunk. Initial source 1cd252acaace6263338be261bdeccf97d999923b, planning requirements 24445949fb32883d9697639d10c25fd121c00e69. Native ordinary admission on December 13 returned empty hold, infrastructure and queue lists.

## Authority decision

The [Core actor model](../../../000/2/design/core-design.md) explicitly treats TTY and agent metadata as attribution. Proving consent requires an independently trusted channel to display the request and attest to the live decision. Establish who controls execution, protects the journal, enrolls the user and verifies the approval offline. Identify hosts where only advisory operation is possible. A process that the requesting agent can impersonate cannot provide this guarantee.

## Delivery sequence

1. Define a canonical request and receipt contract with story, attempt, holder, project, worktree, state, ordered arguments, inputs, proposed effects and expiry. Verify independent proof and enforce protected effects before launch. Preserve existing trusted internal calls.
2. Persist approval before dispatch. Test competing claims, refusals, interruptions and expiry using an injected clock, approval verifier, journal and recording Git executor. Distinguish an unused authorization, uncertain launch and confirmed nonzero exit.
3. Connect the selected authority and protected executor. Use the existing GitRuntime invocation contract. Exercise an offline command outside the catalog in a disposable project. Verify starting state and preservation of unrelated changes.
4. Reconcile immutable redacted receipts into story attachments and events exactly once. Expose approval and execution evidence in story history. Verify projection after planning recovery and reject tampered or mismatched records.
5. Qualify through installed entry points. Update test inventory, verify integration cap, obtain independent review, run authenticated CI and trusted verification, then record the linked PR, delivery and cost evidence.

Keep this story focused on command authorization and evidence. The separate Git version selection and process budget decisions have their own planning records.
