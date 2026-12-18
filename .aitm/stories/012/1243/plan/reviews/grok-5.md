# #1243 · Grok 4.7 review 5

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a2869f-1fb3-7991-972c-8d36fc7c1ec1`, request `ed96303b-0ce4-4f58-8040-3dd9af0461ed`
- Specification SHA-256 `c61aeefa9ebdb225761dd66efcc8c92c4df2be202fadea1d905bd9ee1b94df3b`
- Plan SHA-256 `eb2809f58397329978103aa3c80679604994826b801d1d373fa2d9c2e0527c66`
- Prompt SHA-256 `8ad669145824fea95e00ec6464edd4ae1aeae8a82b01f8de35b6270274baab35`
- Model usage 1,152 cached input, 21,684 new input and 16,981 output tokens. Reported USD 0.0495822. Billing unknown.

## Independent response

**Specification: REQUEST_CHANGES**

1. **Make the epic and #1249 issue text match the manual closeout.** The outcome section correctly keeps `#1243`–`#1249` on the recorded manual route and proves the fourteen guards, publication, and readback on an approved pilot outside that set. The epic row still requires “AITM’s own delivery through Core” and an installed end-to-end delivery, and the #1249 row still says “Prove leaf and epic delivery.” State in both rows that native Done applies to the external pilot and to later AITM work, and that these seven issues are not given a native history.

2. **Pin the Disposition body the live client parses.** The authority call is `GET /users/kburson/projectsV2/24/fields` via `live_housekeeping.list_project_fields`, with same-origin, same-project `Link rel=next` until exhaustion. The mapping then requires `issue_field_id` and `options[].id` → `name.raw`, and equality with field `444515137` and options `87423120`–`87423126`. No supplied response shows those keys. Add one normative body, name the real field and option keys, and compare canonical strings only where that body contains them. Approve from a complete REST result with no GraphQL fetch. Empty, omitted, or truncated GraphQL, including unresolved `hasNextPage`, stays non-authoritative and cannot veto that result. Hold activation until the installed provider returns this body. A fixture that invents keys does not.

**Implementation plan: REQUEST_CHANGES**

1. **Call `select_config` from admission.** After the direct-ref and ancestry checks, `resolve_policy` and `prepare_repository_adoption` still load only `.aitm.toml`. A missing blob becomes `PolicyUnavailable` or “Supply a complete C07 configuration template” before `aitm.user.toml` or `aitm.default.toml` is considered. Route both through `select_config` on that committed tree. Treat a missing candidate as absence. Apply the regular-blob check inside selection, and on an incomplete, unreadable, symlink, directory, or submodule higher path, hold without reading a lower file.

2. **Separate the final rehearsal from the #1245 legacy transcript.** #1249 replays #1245 on the final refs and holds on mismatch, while #1245 closes on a legacy-policy fixture before either root TOML exists. Regenerating the declaration from the final tip and the committed selector will change the policy digest. Compare that replay to the regenerated declaration. Do not require equality with the #1245 fixture transcript.

3. **Parse the pinned field body, and name repairs in the warning tests.** Point the #1247 fixture and parser at the normative list-fields body, and keep seven matching IDs from being marked verified when the keys differ. In #1246, assert the offered set per class: Adopt and Restore for validated priority and sibling-local rank, Restore only for a writable projection from a verified source, and otherwise only Defer plus the named repair (new sizing revision, source correction, authorized graph edit, or administrative repair). Assert Defer remains available under the freeze.
