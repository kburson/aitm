I'll review the JIT draft read-only against the accepted Core pickup scope, the leaf story, and the implementation base. First I'll verify the draft digest and load the contracts it must satisfy.

**PASS**

Draft digest: `757d858e578bca49ada9afeb1138c65e8cb692ef7352c04d544d0f7704837d11`. Implementation base: `7ff10939b2574a99b857e339d0ce70a608f6bbce` (`refs/heads/codex/490-514`).

The revision 4 JIT stays inside the accepted C101 pickup at publication `0945941c6c024b6dd621202b2456696ae1df0154` and leaf story `.aitm/stories/005/514/story.md`: fixture CLI/MCP parity, identical versioned operations, no direct managed effect on the qualified route, one interrupted post-merge closeout replay, and refusals of trip demotion, pivot, and abandonment. Real host proof stays with M2/M3. The four-agent-hour bound is unchanged at 3.5 hours for the witness, verification, and review, plus 0.5 hours for exact aggregate trunk qualification.

Installed entry points and schemas match this base. `core.managed.pr.reconcile` version 1 is `aitm managed pr-reconcile` (`PrOperationArguments`, result schema `aitm.managed-operation-result/v1`). `core.managed.pr.observe` version 1 is the read control. `aitm --json` is a global flag. `dispatch_managed` is the shared dispatcher. The pre-claim `deliver --managed-intent` refusal string is the existing hosted-adapter refusal. C100’s `Runtime.resolve` has no reconcile branch, and `Host` has draft-ack loss only. The planned C101-only recovery mount, post-commit merge-ack loss, and readback hold fit those seams.

Authority stays on the installed runtime. `ManagedLifecycleAccess` is built from the workspace lease. The caller’s session, story, binding, generation, and operation id are equality expectations in `_resolve`. The pull request and incarnation are checked against the retained governed scope in `cli/managed_pr.py::reconcile`. An unauthorized launch that repeats the authorized session string fails that check. Fresh `CommandResult.operation_id` values on refusals are diagnostic only. The retained recovery id stays on the original operation.

No plan-review findings.
