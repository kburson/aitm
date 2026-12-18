# #1243 · Grok 4.7 review 2

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a28693-f50e-7061-b1c2-2bd5a35efcbb`, request `d290c7f7-8323-473a-ae31-d2ee6013e28c`
- Specification SHA-256 `57bcf5c47c3a9e7c1015dbadc632aa7ffa0ddf967478c2d044d5e69c36127d37`
- Plan SHA-256 `c5b1ff48f4785338b7b5b8f46d9c0dff06182c2d74b62614facfb3e5376ef74e`
- Prompt SHA-256 `5ee3efa1f0fc6b8951c4f54df3d9cb18cf37a1cf9e7b843316751e058c6266e0`
- Model usage 2,432 cached input, 19,485 new input and 12,903 output tokens. Reported USD 0.03998536. Billing unknown.

## Independent response

**Specification: REQUEST_CHANGES**

1. **Make REST the authority when GraphQL options are empty.** State that an empty or omitted GraphQL `options` list is non-authoritative. Choice names and IDs come from `GET /users/kburson/projectsV2/24/fields`. That case is not an empty schema, an explicit null, or a conflicting option set. Hold when REST is unavailable, empty, internally inconsistent, or disagrees with a nonempty GraphQL option set. Empty GraphQL must neither block later approval of the seven REST choices nor be stored as verified absence.

2. **Bind check 5 to the #1237 clock.** Remove the millisecond conversion. Clip accepted eligible UTC intervals to the subject’s own cycle and frozen proof endpoint, union overlaps, exclude pauses, convert once to hours, and round once to four decimal places, half-even. An epic uses its own window ending at aggregate qualification. Child intervals stay on those children. Allocated effort stays separate. The #1199 seconds reconstruction remains a non-native witness.

3. **Order drift choices against the planning freeze.** While planning and shared refs are frozen, allow only Defer. Restore and Update wait until the cutover window names that decision as an authorized mutation with a fresh comparison, expected tip, compare-and-swap, and readback. Unattended mode keeps a visible pending warning and changes neither side.

**Implementation plan: REQUEST_CHANGES**

1. **Keep the blocked-by change dark until #1249.** #1246 may add the observation-only path and its tests, but the merged workflow must keep today’s `--apply` behavior until the activation window drains runs and an operator enables suppression for managed targets. Test that managed targets still sync before enablement and that unrelated targets stay on the existing path.

2. **Test the freeze on `reconcile-housekeeping`.** During the freeze, restore and adopt perform no writes. Defer records only the pending warning. An in-window exception requires a new comparison, expected tip, and readback.

3. **Keep #1246 and #1247 on the frozen #1244 interface only.** Use independent fakes. Move typed observation integration to #1248, and drop the requirement that those two issues coordinate during implementation.
