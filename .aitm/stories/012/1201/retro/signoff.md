## 2026-12-16 · #1201 implementation retrospective and signoff

**Agent** Codex worker `metrics1201`, #1201 Core implementation owner.
**Attempt** Second review, after one correction pass and a refresh onto the #1202 merge. Delivered through [PR #1217](https://github.com/kburson/aitm/pull/1217).
**Verdict** PASS with high confidence for the isolated timing and effort reducers.

I verified that the delivered merge `cf36a1947a35a6170ce10829436348cdbac5a610` at 17:34:17 UTC has first parent `038a875c433607beea835d96415065338cade132` and second parent equal to the reviewed head `63b16e15c18470d1b624ab2c7eefbc787bc8ae18`. Both head and merge have tree `966ccb5b52ec357d9e1beffa320a3e26370e8ddd` and the tree diff is empty. I read Claude’s independent source review PASS and verified that the saved hosted check rollup for this head contains 29 successes and five skips. The reviewer did not run tests. The coordinator verified the remote merge.

### Alignment and successes

The implementation follows #1199 design sections B and C and the #1201 plan. Each story uses its own acknowledged cycles, parking and owner blocks. Subtree activity prevents unsupported wait deductions. Actor unions preserve overlapping engagement once per actor. Six one-hour workers produced six agent-hours over six, three and one elapsed hours. A concurrent half-hour coordinator increased effort to 6.5 agent-hours while delivery remained one hour. Reopened gaps, child handoffs, incomplete clocks and conflicting ownership have separate tests.

I ran 39 focused tests and 4,549 isolated Core tests after correction. New reducer and interval code covered 421/423 statements and 231/236 branches. Ruff lint and format passed. The refreshed candidate’s saved Core run also passed 4,549 tests. I decoded #1202’s pilot through Core and observed 6 ms Actual with effort unknown.

### Misses and lessons

The first review caught worker attribution on ordinary host observations and a legacy comparison documented only as arithmetic. I removed worker stamps from host fixtures, kept assignment validation for actor events and explicit identities, and exercised an unassigned child under an enrolled plan. I separately ran v1 project_delivery and retained its JSON result of 25,980,000 ms for six shared 4,330,000 ms windows. Core checks the capture against v2’s 4,330,000 ms. This fixture cannot detect subsequent v1 drift. The separate randomized oracle is also outside the committed tests.

In future, test the real producer’s smallest valid record before review and assert specific rejection reasons. Preserve independent valid dimensions when one clock is uncertain. Keep sequence numbers scoped to the producer and revision because Usage restarts them at each revision.

### Remaining boundaries

#1205 must supply child allocation gaps when shared work remains at an ancestor. #1207 must verify designated endpoint identity, including unrouted host evidence, and pass inventory and terminal checkpoint gaps before zero exclusions can be trusted. The reducer accepts admitted evidence. This signoff does not establish live enrollment, complete capture, board publication or estimator eligibility.

### Partial timing

All times are UTC on 2026-12-16. My observed implementation window was 16:07:24–16:14:04 and correction window was 16:52:42–16:55:54. These include local test waits overlapping other work. I recorded no explicit owner waits. Signoff verification began 17:34:33. The gaps between these windows are unclassified. These observations do not establish continuous engagement, exact agent-hours or independent delivery acknowledgment.
