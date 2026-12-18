# #1243 · Grok 4.7 review 6

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a286a3-9c03-7330-8b58-e80b34781722`, request `13895fa0-39ad-4d35-821b-841b928090c2`
- Specification SHA-256 `f3bfa9e48b8fd3362096f02019b1aa55e7efdf704f88639500b9682bb3965232`
- Plan SHA-256 `531257ba18603e3db08cdfd286f550c0d051b43d8da7b01db001579f1f7c8bd1`
- Prompt SHA-256 `59a42cda7a09fa9b3d279ab319481b0f3b0eca91d4edc0a9e8683ad9eb90969e`
- Model usage 1,664 cached input, 21,914 new input and 12,405 output tokens. Reported USD 0.0404906. Billing unknown.

## Independent response

**Specification: REQUEST_CHANGES**

1. **Align the epic and #1249 acceptance cells with manual closeout.** The outcome text now keeps native Done on an approved pilot outside `#1243`–`#1249` and closes those seven issues manually. The epic acceptance cell still requires an installed end-to-end delivery, and the #1249 acceptance cell still says “Prove leaf and epic delivery.” State in both acceptance cells that the leaf and the epic are that external pilot, and that these seven issues stay on the recorded manual route with no native history.

2. **Separate the live field-list body from the projection.** The normative array requires `issue_field_id` and `options[].name.raw`. The only client in the packet selects GraphQL `options{id name}` with a scalar `name`, and no wire body shows those projection keys. Specify the keys `list_project_fields` parses from `GET /users/kburson/projectsV2/24/fields`, then the flatten rules: option-name string to the canonical raw name, numeric field `id` kept distinct from `node_id`. Compare a complete GraphQL page only after mapping GraphQL field `id` to `node_id` and GraphQL `options[].name` to that canonical string (`dataType` matched to `single_select` without case sensitivity). A complete REST result still approves with no GraphQL fetch. Empty, omitted, or truncated GraphQL, including unresolved `hasNextPage`, stays non-authoritative and cannot veto. Hold activation until the installed provider returns that wire body. A fixture that invents `name.raw` does not.

**Implementation plan: REQUEST_CHANGES**

1. **Feed `list_project_fields` output into the Project 24 parser.** #1247 pins the fixture to `name.raw` and rejects every other key even when all seven option IDs match, while #1246 only specifies the GET and `Link` walk. Point both at the spec’s wire contract. Add a hermetic test that the paginated client output is the parser input, with no second invented body. Keep seven matching IDs unverified when the name key or field identity key differs. Keep an incomplete GraphQL set from being stored as verified absence or as a conflict.

2. **Pin choice direction and one repair per class.** Assert `restore` is “Restore GitHub from planning” and `adopt` is “Update planning from GitHub.” After handoff, assert both for validated priority and sibling-local rank, Restore only for a writable projection from a verified source, and otherwise only Defer. Assert the warning names a new sizing revision for size and estimate, source correction for proof and status fields, an authorized graph edit for blockers, and administrative repair for membership or identity. Assert Defer remains available under the freeze, and that a release covers one named decision.
