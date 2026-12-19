[00:34:54]
**Verdict: REQUEST_CHANGES**

**SHA256 (as supplied, not independently computed, since no tools were used):** `30e66ca63b11316b20fcebbf67121bc72b7ed0407b08c1195f1045d020827e6f`

## Material blockers

**B1 · Hierarchy conflicts with the sizing caps.**
- The spec says to deliver 15 numbered capabilities "under #1". It also caps each epic at 8 new children, each at most 4 agent-hours.
- If the capabilities are direct children of #1, the 8-child cap is breached.
- Most capabilities (for example 01, 03, 05, 10) cannot fit in 4 agent-hours, so they cannot be stories.
- "Increment" (needs a demo and rollback) and "child" (capped at 4 hours) are also not reconciled.
- **Minimum fix:** State that each numbered capability is a child epic, grouped under #1 within the 8-child cap (for example via intermediate epics, or 01–02 scoped inside #1249/#1243). Stories under those epics carry the 4-hour cap. The demo and rollback requirement applies at the capability level.

**B2 · 01/02 cannot close under either allowed route.**
- 01 and 02 are new capabilities under #1, but they are prerequisites for #1249/#1243 activation.
- Native closure isn't available: 02 forbids "any dependency on their terminal state before activation", and native completion only exists after activation.
- Manual closure isn't available either: "No new epic inherits a manual closeout exemption."
- So 01/02 have no valid closure route, and activation may be gated on them.
- **Minimum fix:** Pick one and state it:
  - (a) 01/02 are delivered as scope within existing #1249/#1243, under their existing manual signoff, with no new issues; or
  - (b) 01/02 are new issues whose outputs may be used before activation, but which close natively only after activation, and activation does not depend on their terminal state.

## Optional suggestions

1. **01 owner gate:** A declined or missing pilot-supersession approval stalls the whole roadmap indefinitely. Record that decision as an explicit precondition before 01 planning, and name the fallback, even if the fallback is just "hold".
2. **02 "both profiles":** Name the two profiles (presumably local Git and hosted).
3. **03 trust anchor:** Say how the external trust source is established on first launcher install. An owner-consented trust root would close the bootstrap gap.
4. **03 wording:** "Missing means block before network" reads as conflicting with "offer to locate and install". Clarify that network use happens only after explicit consent.
5. **04 naming:** The tracked project `.aitm/user.toml` is easily confused with 14's local private user preferences. Consider renaming, or state the distinction explicitly.
6. **Dependency order:** State the capability dependencies so the plan can check them. For example: 04→03, 08→05, 10→07+09, 11→07, 13→12, 15→03+12.
7. **MVP cut line:** Mark which capabilities form the first releasable set versus later ones. This bounds acceptance scope.