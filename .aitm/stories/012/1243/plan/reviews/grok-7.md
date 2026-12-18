# #1243 · Grok 4.7 review 7

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a286a6-a77f-78a2-a1e0-89422e2fc84e`, request `f55f4149-09ab-4ff8-b666-4c31b9d91d06`
- Specification SHA-256 `075e53968e62454688f91af81c12ed2b7b42afe8e88e664e6e4d797a2141d773`
- Plan SHA-256 `5d0acb5fae3688dc0bae16ec351cb7e02807c85d23e6fcf46779dfd56261327f`
- Prompt SHA-256 `a622672504eb4fe627289c73940ded0164250f3a846d45ed6c1e5c3b231b2d95`
- Model usage 2,048 cached input, 22,112 new input and 9,914 output tokens. Reported USD 0.03560888. Billing unknown.

## Independent response

**Specification: ACCEPT**

The revised epic and #1249 acceptance cells, the REST wire contract, and the GraphQL non-veto rule close the earlier findings. No unresolved blocker.

**Implementation plan: REQUEST_CHANGES**

1. **#1247 still rejects the verified wire body.** “Reject alternate keys” fails the normative sample, which includes `created_at`, `updated_at`, `description`, `html`, and `color`. The spec says to ignore those and flatten only `options[].name.raw`. “Captured projection” also reads as a second, pre-flattened fixture. Make the #1247 fixture the unchanged wire sample. Pass `list_project_fields` page arrays through with objects unrewritten (#1246). Accept ignored extras. Hold when a required identity key or `name.raw` is missing, renamed, or wrong-typed, even if all seven option IDs match. Keep the #1248 test as that same output into the parser, with no reshape.
