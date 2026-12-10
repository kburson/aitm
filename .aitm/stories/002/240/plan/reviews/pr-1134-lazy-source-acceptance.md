# Independent source acceptance for #240

Grok 4.7 read-only review completed by `2026-12-10T08:52:23Z` in provider session `01a25f24-4020-7a31-b806-2b83dde7773a`.

Tested merge `7f292cd96c854efba180fd431bf08f8ae09ee712` and tree `775bd0cfcdd65937cfaadbd34a8bc8824f371be5`. [Trusted CI verification](../pr-1134-lazy-verifier.json) · [Core results](../pr-1134-lazy-core.json)

I'll review PR #1134 against the accepted JIT, Core plan, and the exact patch and verifier files, using only read-only inspection.

**PASS**

Reviewed tree `775bd0cfcdd65937cfaadbd34a8bc8824f371be5` (tested merge `7f292cd96c854efba180fd431bf08f8ae09ee712`, head `aac250187de4803b16034247cd475719495634c1`, base `5b81225c46288f636e3df90c8850cdaa57fc66e5`). No material findings.

C87 matches the accepted JIT and the Core lifecycle scope. `cli/managed_catalog.py` is the single v1 registry (`core.managed.catalog|create|reconcile|pickup|backfill|retire`), with strict argument models, two-token commands, and catalog JSON that omits handler names. `cli/catalog.py` derives `ROUTES` from that registry. `dispatch_managed` resolves the operation and validates the model before any service call. `cli/app.py` keeps managed help on that same metadata, preserves global and per-command `--json`, and leaves `CommandResult` / `aitm.command-result/v1` unchanged. Managed output is `aitm.managed-operation-result/v1` around that result. Pending provision stays `publication=pending`, with proof refs only from verified `ProvisionResult.evidence`.

The installed runtime is selected with `_active_installation`, `preflight_policy`, and the enabled committed `githost` extension’s `ManagedLifecycleRegistration` factory, then anchored by `InstalledManagedRuntime`. `ServicePorts.managed_lifecycle` is the qualified injection seam. Public arguments are scope expectations. Create and reconcile share the retained C96/C83 request. Reconcile reads the retained incarnation before provision. Pickup calls `cli.lifecycle.handle(("promote",), ..., managed_pickup=True)` only when the committed workflow edge includes `core.dev.prepare-binding`. Backfill calls `backfill_target` for the literal anchored refs. Retirement calls `RetirementService.run` for the attested intent. Stock Core adds no provider client.

The mounted Core witness uses the C83 `Host` double, the C82 backfill fixture, and the C85 retirement fixture. `tests/integration/test_c87.py` shows a lost branch acknowledgement, the same branch dispatch on reconcile, no planning attempt on resource creation, and Develop only after the prepared draft readback. That is Core qualification with provider doubles. Live Git host transport remains the later M2/M3 qualification. The trusted verifier records `status: pass` for this tree.
