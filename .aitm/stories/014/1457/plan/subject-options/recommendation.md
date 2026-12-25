**Select A. No approval to create subjects, set a budget, issue work, or run live effects.**

**Parent:** “Review Blocked-By adds and removes for one issue.” New, non-epic, non-bootstrap, closeable, with exactly one required child. Dependencies sit outside #1402, #1455, and the gated wave. No edge either way with #1402, #1455, #1461, or outcome 10. The #1455 delivery target stays in the plan.

**Leaf:** “Opt-in Blocked-By preview lists exact adds and removes.” Print the add and remove pairs already computed for that one issue, then return on the `--check` path before any planning-file, board, or relationship write. Default output stays byte-compatible. Reconcile, repair, and sync rules stay unchanged.

**Acceptance:** Deterministic tests cover add, remove, no change, and zero mutations. The parent closes when that leaf has landed and default behavior is unchanged. Stop if preview needs a write or an algorithm change.

**Hours:** 3–5 feature agent-hours, cap 5, then hold. Excludes #1455’s 13–18, already including outcome 40. The cap does not trip the four-hour #1455 stop.

**Authority:** Choosing A is scope selection. Owner selection, the cap, and later authorization remain required. #1455 delivers evidence to #1402 without amending it.

**Existing work fails.** A pair needs fresh issuance of both subjects, wave independence, and one unfinished required leaf. #1238 is existing SDK work, #523 a 21.5-hour ineligible epic, and #1260’s chain depends on #1402. No open direct pair qualifies. None can show the two initial issuances. Leave #1461 unranked.

**Rank:** (1) A — `--check` already computes the sets, and writes can stay closed. (2) D — if no feature cap is set, or outcome 20 has no safe route. (3) B (~2–3h) changes the qualification launcher, possibly outside product scope, where #1402 M1 saw only a category. (4) C — a summary required by outcome 10 is circular. The excerpt has no issuance-reservation tally, so those counts need a migration-output change.

**Limits:** Outcome 20 waits until authorized issuance creates this pair and the live graph matches. The cap assumes tests already fake GitHub and files. Preview states identities only. Discoveries stay unranked and edgeless.