# Initial independent C89 plan findings

Grok 4.7 provider session `01a25f28-306d-7583-841c-81a5424b973f`. The amended plan explicitly maps all outcomes and keeps the existing C87 argument contracts unchanged. [Accepted re-review](2026-12-10-jit-review.md)

I'll review the accepted packet against the planning publication and source worktree, read-only, and start by confirming the draft digest and implementation base.

**FAIL**

Draft digest: `3f4cb34ab4a5cbc81dfa44380c8092b00d2f836fea72e5c42d893d33c8e50d1f`. Implementation base: `7559a8931eecc4d82207deb5a6dea1a4bea60ed2`. Plan review only. The digest was not recomputed in this read-only pass. The landing record names that integration commit, and the inspected Core tree is the #242 worktree.

1. Close the local-outcome map before Develop. The draft maps unavailable/unsupported to unavailable, blocked/refused/held to refusal, conflict to conflict, and verified to completed. Delivered results also include `GovernedEffectResult` `prepared` and `held`, `RefreshDecision` `retained`, `rework`, and `unchanged`, and `ManagedDeliveryResult` `historical`. C87 already maps retirement `held` to conflict and `pending` to unavailable without treating it as a completed host effect. `prepared` must follow that non-completion rule. Name every remaining status, and make any unmapped status fail closed.

2. Do not add required binding or generation fields to `ScopedArguments`. That model is the shared version-1 base for create, reconcile, pickup, backfill, and retire. Put the C89 selectors on new argument and result models, set `module` to `aitm_core.cli.managed_pr` (the registry default remains `aitm_core.cli.managed_lifecycle`), and keep catalog and result schema ids at `aitm.managed-operation-catalog/v1` and `aitm.managed-operation-result/v1`.

The eight `managed pr-*` routes, version-1 registry, `GovernedPrService.run` / `refresh_target` / `observe_pr` / `reconcile(session, original.intent)`, and runtime-owned access match the installed contracts. Caller fields stay selectors. Session, grant, proof, claim, and retained intent stay on `ManagedLifecycleAccess` and the new invocations. `IncarnationRecord.governed`, `OrderedEffectAuthority._history` / `_find` / `original_send`, and `SourceFinding` (`finding_id`, `required`, open/resolved/dismissed) exist. Redraft stays off this mount. The 3.5-hour estimate remains inside the four-hour JIT cap, with a return to planning if the journal or review seam grows. The witness may double only external observations, CI, host effect, and shared-planning transport.
