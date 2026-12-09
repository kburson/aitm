# #486 EP17 planning admission

Deliver legacy adoption and workflow cutover within the [accepted Core plan](../../../000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) and [delivery ledger](../../../000/2/plan/2026-11-26-core-mini-epic-ledger.md) at publication `0945941c6c024b6dd621202b2456696ae1df0154`. Both inputs match that publication. The 21 agent-hour estimate is a planning estimate.

EP16 [#485](https://github.com/kburson/aitm/issues/485) is Done. Ordinary native delivery admission returned an empty hold, infrastructure and queue list from trunk `f414ab0c161264f94d5d5b42c3f935895b6c3019`. The newly authenticated observations were published at planning `458238c32`. GitHub reports all nine upstream issues Closed, Completed and Done. Each linked delivery below was merged and its merge commit is an ancestor of the pinned trunk.

| Required issue | Verified delivery |
| --- | --- |
| #8 | [#534](https://github.com/kburson/aitm/pull/534) |
| #13 | [#547](https://github.com/kburson/aitm/pull/547) |
| #23 | [#559](https://github.com/kburson/aitm/pull/559) |
| #35 | [#578](https://github.com/kburson/aitm/pull/578) |
| #81 | [#1062](https://github.com/kburson/aitm/pull/1062) |
| #500 | [#560](https://github.com/kburson/aitm/pull/560) |
| #502 | [#579](https://github.com/kburson/aitm/pull/579) |
| #504 | [#584](https://github.com/kburson/aitm/pull/584) |
| #508 | [#1064](https://github.com/kburson/aitm/pull/1064) |

## Delivery sequence

- [ ] Reserve a draft EP17 integration resource on verified trunk. Verify the draft base, reservation head and unchanged tree, and publish the epic Dev checkpoint before child Planning.
- [ ] Deliver #78 C77. Map explicit legacy kinds and preserve header provenance. Missing, unknown and contradictory kinds produce unresolved inventory. Use isolated parameterized tests for all supported kinds and unresolved cases.
- [ ] Deliver #53 C46 on #78's verified integration landing. Inventory pinned legacy data and transform known shapes deterministically. Prove actual legacy #1 and #2 retain epic kind and that dry run remains read-only with unbound outputs before declaration.
- [ ] Deliver #54 C47. Prove stable adoption identity across clones and tip advances, exact proposal inputs, and precedence of the committed declaration.
- [ ] Deliver #55 C48. Use the same pure tree builder for preview and apply. Verify same-input equivalence, snapshot preservation, validated history, atomic publication and fail-closed unresolved kind.
- [ ] Deliver #510 C98. Prove configured workflow revision reconciliation through a fresh clone, with resumable verified closeout and explicit holds for unknown state, unresolved resource identity and pending host effects.
- [ ] Deliver #56 C51 as integration owner after the five verified sibling landings. Qualify actual migration and review import, audit full-corpus coverage and validate second-clone behavior. Verify the composed candidate against trunk before admission and verify the exact trunk push afterward.

Each leaf needs its own pinned planning and pickup evidence. Use isolated unit tests and keep integration coverage at external boundaries. Require authenticated candidate CI, trusted verification and independent exact-source review. Record Linked PR, delivery verification, retrospective and Agent Cost as each leaf closes. Close the epic after the composed delivery and its own retrospective, sign-off and board readback.

## Review route

The registered peer-review primary currently fails validation. Its dry-run recovery also reports unresolved hook state in another worktree. Existing records for EP16 demonstrate an independent Grok source-acceptance route alongside the trusted verifier. Assess its availability before any candidate advances to Review.
