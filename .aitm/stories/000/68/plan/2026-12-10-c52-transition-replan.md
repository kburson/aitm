# C52 local transition batching implementation plan

> Use the executing-plans workflow for these steps.

**Goal** — Clear the unchanged strict one-second reference gate on each of five installed, locally committed transitions.

**Architecture** — Reduce native Git process launches within planning history validation. Keep existing literal-object selection, native tree resolution, ancestry checks, content validation, repair, and write exclusion.

**Spec** — [C52 pickup](2026-12-10-c52-pickup.md) and [owner-approved gate](../../004/491/plan/2026-12-10-approved-measured-read-gate.md).

## Evidence and scope

PR #1154 head `f1448f11603599717e143c1ecb6780e34fd11b2b` missed its first declared transition lane on the pinned Git at 1,033.38 and 1,001.26 ms of five. All remaining four qualification nodes passed. The exploratory native batching run in a discarded copy of the same head yielded five local totals from 740.16 to 778.10 ms under higher observed load. That run establishes feasibility and cannot qualify the production change. [Measurements](pr-1154-local-isolated-and-spike.json)

Keep the changes in #68. Limit production changes to `store/objects.py` and the native v1 history walk in `store/validation.py`. Keep legacy prefix/cutover validation, root validation, rejection reasons, literal ref checks, same-tree handling, repair, lease and CAS under their existing contracts. Preserve read thresholds, all guarded tests per host, exact same installed candidate/released wheel qualification, and the remaining C59 and C50 release gates.

## Implementation and verification

- [ ] Reuse the isolated native Git environment. Add a repository method that reads raw commit contents and resolved root-tree metadata from `cat-file --batch-command` for small fixed-size groups. Use literal validated commit IDs with `contents` and the same `^{tree}` used by existing `read_tree` with `info`. Validate framing, returned object identities, expected types, byte sizes, and response exhaustion. Extract raw parents using the same parser as the existing single-object route. Do not read tree bodies or use a persistent cache.
- [ ] In the v1 walk, preserve `rev-list` versus raw-parent checks and the original content-check order and outcomes. Use the resulting pinned snapshots only for successfully parsed groups. If the command is unsupported or errors, or a response has a missing or malformed object, use the existing reads for that group so early integrity failures still precede later read errors. Keep existing repository adapters working through the original methods if they do not implement batching. Bound each request group; do not retain raw response bytes for the history.
- [ ] Add focused permanent coverage for the new adapter protocol, fallback and preservation of raw ancestry checks where existing fixtures give no coverage. Keep all exploratory timing scripts and modified copies outside Git and dispose of them. Run existing planning history (including legacy and repair), planning store and native Git integration coverage using the established test lanes.
- [ ] Run the first exact committed candidate's isolated transition then all remaining C52 nodes as declared in the pickup. Record every trial, host load, and phase span. Confirm exact hosted CI and trusted verifier, independent review on the same head, and native delivery and close evidence. A missed budget blocks this candidate and triggers replan.
