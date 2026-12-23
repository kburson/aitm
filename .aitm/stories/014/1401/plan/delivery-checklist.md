# #1401 · Attempt 1 · Prerequisite audit

Codex implements and owns closure. Owner authorized bootstrap only for #1399–1402 and #1176. No live qualification, changed protection or production credential authority. Trunk 5a2b0f789, planning 11ed7d75a. Native admission clear.

## Evidence · 2026-12-22 UTC

Ran the broker, Git host, projection, backlog and live housekeeping test modules against privately installed Core and GitHub at 5a2b0f789. All 16 tests passed. These controls explicitly expect missing qualification and dispatch refusal. The simulated broker rejects all merge methods. The installed GitHub runtime resolves no PR mutation session. An ordinary GitHub CLI credential cannot supply operation-specific authority.

[Core contracts #233](https://github.com/kburson/aitm/issues/233), [claims #234](https://github.com/kburson/aitm/issues/234) and [managed policy #241](https://github.com/kburson/aitm/issues/241) are delivered. The [harness draft](../../../../drafts/2026-11/20261108-1310-harness/draft.md) still budgets separate work for runtime identity and broker scope, and for tool, credential and network containment. Neither is implemented by the [M2 fixtures](../../../005/524/plan/provider.md). The [#158 evidence](../../../001/133/attachments/2026-11-11-merge-fence-design-evidence.md) shows why a head-only merge cannot establish a safe landing. The current trunk rule requires a PR and the strict coverage check, with zero required approving reviews. No inference of atomic authorization from these settings.

## Gates

- [x] Establish trusted harness and broker implementation scope before Dev. Keep unqualified routes refused. No in-process fallback for independent authorization.
- [x] Inject a scoped capability provider and exercise operation identity, authenticated proof binding and refusal before effect. Verify lost-reply recovery by observation, including concurrent hold and moved-base cases.
- [x] Use an isolated codex/1401-governed-provider branch targeting trunk after independent plan and JIT acceptance. Require failing unit tests, coverage limits, draft PR, exact authenticated CI, trusted verifier and independent SAR/XPR before merge.
- [x] Verify installed delivery with signed evidence, costs, partial Actual, native links and board reconciliation. #1176 separately owns live qualification on approved resources.

## Refinement · 2026-12-23 UTC

Owner selected cooperative agent roles using a single GitHub machine reviewer. [Qualification and verified teardown](2026-12-22-1401-roles.md). No Codespace or second OS login. This updates the proposed containment model. Scope is the installed provider path with controlled doubles. The coordinator owns its authenticated external authority and durable journal. No new operating service, product credentials, machine account access to kburson/aitm, merge permission or #1176 live grant. Estimate four agent-hours including tests, provider bridge, installed validation, review and closeout. Reassess after the first installed operation. Hosted qualification remains separate.

## Dev checkpoint · 2026-12-23T00:53:07Z

Installed readiness proof at d70c6b0b3. [Catalog scope](2026-12-23-1401-catalog.md) independently reviewed and accepted before expansion. No increase to the four-hour estimate.

[Independent SAR and XPR accepted](reviews/source-1411.md) at 507be65cca2086cde122853bb45d94ec4f1d2d95. Final admission and merge pending.

## Integrated verification · 2026-12-23T01:16:53Z

[Signed delivery and Agent Cost](../retro/close.md). Installed landed replay passed. Disposable trial cleanup verified. GitHub closed completed 2026-12-23T01:17:06Z. Verified Project 24 Done, Delivered, linked PR #1411 and partial Actual 2026-12-23T01:17:10Z.
