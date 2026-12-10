# Independent source acceptance for #1136

Grok 4.7 read-only review completed by `2026-12-10T10:14:23Z` in provider session `01a25f6f-b629-7802-96d7-82f6b640ab4a`.

Tested merge `e00eda83aa73d11f3434a02b7d368f85892aff20` and tree `98e24ded13ad9bd67d8be75f7b6e8b55d8185e98`. [Trusted CI verification](../pr-1137-initial-verifier.json) · [Core results](../pr-1137-initial-core.json)

I'll review PR #1137 against the accepted JIT and the trusted verifier artifacts, read-only.

The review stays read-only. I'll read the verifier, Core selection, JIT, and the exact patch next.

**PASS**

Reviewed tree `98e24ded13ad9bd67d8be75f7b6e8b55d8185e98` (tested merge `e00eda83aa73d11f3434a02b7d368f85892aff20`, head `210b63fee7bdd40d9a692c94d1064bb4c3531ebe`, base `13d7b4dcb1e04c3f6d3523d4d127c1fa63d1200e`). The trusted verifier is a pass for that tree, and the authenticated Core selection matches it. No material findings.

The narrow hosted phase producer matches the accepted JIT. `InstalledManagedRuntime.resolve_hosted_phase` and `select_installed_managed_runtime` keep the existing C87/C89 predicate and mount only the selected committed installation. `installed_hosted_phase_ports` checks the story, holder, generation, and session, then the phase capability, before any handler effect. It projects only `candidate_verification`, `composed_source_observation`, and `implementation_binding` for promote and demote, and only the first two for review and evidence reconciliation. Sign-off and test keep stock Core ports. Runtime write, policy, preflight, delivery-fence, and extension overrides are not forwarded. Explicit `ports=` returns unchanged. Local `githost = "none"`, Spike, epic, evidence-only, and non-review demote edges never load the phase runtime. `cli/app.py` and the managed catalog are unchanged.

The installed witness in `tests/integration/test_hosted_phase_ports.py` uses a non-editable wheel and a file-only repository. A missing capability and a foreign binding leave the tip unchanged and do not call the host. A real pending check stops on `core.dev.review-candidate-current` / `unavailable:hosted-verification-pending` with the story journal unchanged. An exact passing candidate then moves Dev to Review and records that same candidate and execution proof. Existing focused tests only gain an explicit empty `ServicePorts` or a contract field so the new gate is not entered. Their outcome assertions are intact.
