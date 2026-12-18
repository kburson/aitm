# #1243 · Grok 4.7 review 1

Independent read-only CLI review requested `grok-4.7` and returned `grok-4.7-build`. The registered primary was unavailable. The request included the epic and six child scopes, design, implementation plan and selected source context from bcd4add84. No web, shell or delegated agents.

- Session `01a28690-611a-7c30-b701-35a99d4dd3a0`, request `41021d23-bd1b-4a69-ab32-a7af5b2fff53`
- Specification SHA-256 `67161705c41aa0af1156c32c05aa5d06a987bed9d824568167071d1c38573dfb`
- Plan SHA-256 `8ae4f588113a8a31b9610f226bef8a3a5a539f0db635f61cf783c9451fcbc3bb`
- Prompt SHA-256 `813bfed7fcc3966d1193464cdfe662b10a797a320935d3bae037e95f3e894696`
- Model usage 20,224 cached input, 20,844 new input and 11,439 output tokens. Reported USD 0.04094756. Billing unknown.

## Independent response

**Specification: REQUEST_CHANGES**

1. **Name the #1237 waiver.** #1237 forbids a new config file. This spec must state that the ban is lifted only for root `aitm.user.toml` and `aitm.default.toml`, that a present user file replaces the default in full, and that every other install still uses `.aitm.toml` and configurable guard sets.

2. **Bind check 5 to the #1237 clock.** State that an epic Actual uses that epic’s own clipped window, child intervals stay on those children, allocated effort is separate, pauses are excluded, and the value is rounded once to four decimal places, half-even. As written, “child-specific windows” and “round once” can be implemented as a child-hour sum with a different rounding rule.

3. **Classify drift fields before the three choices.** Keep Restore GitHub from planning, Update planning from GitHub, and Defer. Mark Disposition, Agent Cost, Cost, Actual, coverage, estimate, size, signoff, merged revision, PR links, and issue state as source-correct-only. Updating planning from GitHub must not copy those into proof or satisfy Done. External closure stays an observation. Say which remaining fields are restorable or adoptable, and that an unavailable choice is explained, not defaulted.

**Implementation plan: REQUEST_CHANGES**

1. **Keep the epic and six children intact.** The 10 h, 12 h, 6 h, 8 h, and 5 h stories exceed the four-hour native leaf cap, and splitting them before the wave adds issues. Close these six on the manual bootstrap route. Apply the cap only if one is later picked up as a native leaf. Do not raise the cap.

2. **Split concurrent ownership.** #1246 and #1247 both write `G/housekeeping.py`. Give #1246 transport, drift, and `reconcile-housekeeping`, and #1247 the Project 24 map and check matrix, behind one interface frozen in #1244. Do not reuse the disposable host’s `FIELDS` map or its GraphQL `options` query for Project 24.

3. **Keep the seven REST choices unapproved.** Fixture the live IDs from `GET /users/kburson/projectsV2/24/fields`, including empty GraphQL options plus seven REST choices, explicit null, omission, and conflicts. Until a separate approval artifact exists, matching IDs still hold. Add one test where that hold blocks `update-disposition`.

4. **Change the example override.** `idle_gap_minutes` can change Actual, coverage, and training exclusion. Use a documented non-authority difference that leaves identity, routes, and all fourteen checks identical. Add tests for an incomplete user file (no merge and no fallback) and for a present non-blob user path while the default is valid (hold).

5. **Add the #1237 and cutover witnesses to #1248 and #1249.** Housekeeping stays out of `record.guards`, the terminal write set, and `guard_reads`. Cover no-send replay, disposal without sibling effects, recovery-checkpoint replay, and lost-ack probe-before-retry. The pilot leaf and parent must be issues other than #1243–#1249. #1249 must not invent a native history for the bootstrap epic.
