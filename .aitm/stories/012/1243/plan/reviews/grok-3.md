# #1243 · Grok 4.7 review 3

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a28697-487d-7cf3-bfca-74a694458e76`, request `b79d51f5-2c21-4da9-b3ad-51e7ca52a01a`
- Specification SHA-256 `834d84f06b1518c9fafebdaf705c36f4e3e710b91704b07d549a3ace3f7977e4`
- Plan SHA-256 `083c7e10bd313abd4ff3f6cc1b6e0c6897bee1936211ff42afcf7e939c9c69b3`
- Prompt SHA-256 `8baae82b80dffb3e6ee638e152ef851f5738e6662b9175de307d549b29973501`
- Model usage 0 cached input, 22,003 new input and 17,232 output tokens. Reported USD 0.05011532. Billing unknown.

## Independent response

**Specification: REQUEST_CHANGES**

1. **Make post-publication status sync read-only.** Closure, disposition, and blocker projection stay inside the pre-seal guarded deltas and the single existing terminal batch. After publish and acknowledge, only audit and operator reconciliation run. A second “synchronize closure and status” writer after Done races the observation-only blocked-by handoff and can consume the future Done event.

2. **Treat incomplete GraphQL as non-authoritative.** Compare option names and IDs only to a fully paginated GraphQL list. A truncated page, including `hasNextPage`, is unavailable. It must not count as a nonempty conflict, must not veto the seven REST choices, and must not be stored as the verified option set. Empty or omitted GraphQL stays non-authoritative, as already written.

**Implementation plan: REQUEST_CHANGES**

1. **Refuse managed restore and adopt until #1249 enablement.** `#1246` may ship preview, Defer, and the dark suppression path. While suppression is off, `reconcile-housekeeping` must not write managed targets, including blocker projection. Test that `--apply` still syncs every target before enablement, that managed restore/adopt is refused in that period, and that after the drained #1249 switch only managed targets are observation-only.

2. **Finish rehearsal before the activation window.** Keep these six children. Final-tip migration replay, both-profile 14-guard pass and injected-failure runs, and both drift choices complete and are reviewed before the window is authorized. Limit the live #1249 steps to drain, enable suppression, compare-and-swap apply, readback, and rollback. The 5-hour figure covers that window, not a repeat of the 10-hour rehearsal.

3. **Preserve admission gates and hermetic field proof.** Run `select_config` only after the current direct-ref, ancestor, and regular-blob checks, on the committed tree. In `#1247`, drive empty, omitted, and truncated GraphQL from fixtures against complete REST; do not call live GitHub from unit tests; assert that incomplete GraphQL is not stored as verified absence. In the timing tests, clip to the subject’s own cycle and frozen proof endpoint, then convert once and round once to four decimals, half-even.
