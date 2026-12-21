# M6 scope and product order · 21 December 2026

This amendment to product #1 supersedes the earlier grouping under #1171. The owner requested a planning correction, independent review and a stop before implementation. Symbols below identify new GitHub items. The binding table will supply their permanent numbers. Estimates are preliminary implementation agent-hours. Existing story requirements survive except where explicitly transferred. The approved baseline is planning commit eed2a042cc142e8a4b8707a8cf192bec1d20864f.

## Product admission

Finish the highest priority open epic before admitting the next sibling. Ranks compare only siblings, lower first. Children inherit every parent gate. Check native blockers, permissions and delivery admission again at pickup. If blocked, escalate instead of advancing silently. No dependency on an unrelated predecessor merely to express rank.

| Product rank | Epic or story | Direct prerequisite changes |
|---:|---|---|
| 340 | #1240 private maps, completed | Unchanged |
| 345 | #1171 Hosted Viewer and dependency maps | No parent blocker. Children gate delivery. |
| 350–400 | #1260, #1267, #1274, #1282, #1288, #1293 | Unchanged, ten apart |
| 410–460 | #1299, #1305, #1313, #1319, #1325, #1331 | Unchanged, ten apart |
| 465 | MET Production metrics publication and Viewer parity | #1171, #1313 and #1331 |
| 470 | #1338 Coordinated upgrades | Unchanged |
| 480 | #1238 Extension SDK | Unchanged |
| 490 | #523 Adaptive estimation | Unchanged |
| 495 | REL Viewer distribution decision and optional release | #1171 and MET |
| 510 | #1176 Governed GitHub PR activation | Unchanged |

Hosting uses the qualified private installation and existing public Pages route. It requires neither the later release selector nor new metrics. MET waits for the hosted target, M11 projection and reconciliation, and M14 participation and usage evidence. Neither M11 nor M14 guarantees the atomicity and billing needed here. Reuse accepted capabilities and close only the gaps. #1199 and #230 supply baseline measurement contracts. M10 and M13 govern gaps and supplements where applicable. #523 consumes eligible effort evidence, not hosted parity. No estimator, coordinated upgrades or third-party SDK is needed for a pinned single-project qualification. REL follows the product work through #523 by rank. It does not require a live PR mutation provider. If release needs any excluded capability, hold and revisit dependencies before proceeding.

## #1171 · Dev · 14 hours including original #258 estimate

Keep the epic open in Dev because implementation has landed. Preserve original events, PRs and estimates. Record current administrative reconciliation only. No invented historical phases, clocks, grants or replacement for the epic. Close after all four children are signed off and the same current, authorized hosted release and local fallback pass combined readback. Metrics and distribution move intact to MET and REL.

| Child rank | Work | Hours | Native blockers |
|---:|---|---:|---|
| 50 | #258 Synthetic Pages and scoped issue links | 3.5 | #256 |
| 52 | DATA Publish the approved real Viewer snapshot | 4 | #258, #524 |
| 55 | REC Qualify hosted refresh and recovery | 3.5 | DATA |
| 140.8 | #1241 Hosted dependency maps | 3 | #1240, #258, REC |

The owner directed Done for the delivered #258 slice. Record that slice only after verifying reviewed merges #1378 and #1379, the exact synthetic release on two deployments, preserved coverage, and browser link scope. Transfer the original real-data acceptance to DATA and REC before closing. Link the original scope and both successor IDs, retain Actual coverage as partial and leave unsupported amounts blank. Local browser clock checks against identical hosted bytes are supplemental evidence only. REC owns the hosted stale indication with two distinct source snapshots. No synthetic result qualifies real hosting.

### DATA · Publish the approved real Viewer snapshot

#524 delivered the M2 GitHub provider and authoritative issuer and issue URL formatter required for real links. Verify that provider identity and the selected repository namespace before using its formatter. #524 grants no publication permission.

- Bind explicit owner approval to audience, exact public issue and field list, M2 destination authority, allowed origin and route, UTC source cutoff, release digest and rollback owner. No approval is implied. Require separate routing review for a restricted audience and an M6 scope change for another formal public target.
- Use the installed provider and approved source. Reject foreign links, extra fields and private data in HTML, JSON, manifests, diagnostics and alternate assets. No credentials, metrics, discussion transcripts or raw receipts. Preserve coverage and the private local fallback.
- Compare authenticated artifact and permission evidence with independent anonymous HTTPS browser readback of origin, pin, digest, links and alternate routes. A restricted route instead requires authenticated positive and negative readback. Stop on drift.

### REC · Qualify hosted refresh and recovery

- Exercise approved manual dispatch with two distinct authorized snapshots. Verify changed pin and digest, UTC cutoff and stale indication, coverage and local continuity. Independently check direct and alternate paths and cached responses.
- Fail a refresh, supersede another, recover after interruption and prove last-good readback only while still authorized. On narrowing or revocation withdraw ineligible artifacts and pointers and verify origin behavior. Public copies cannot be recalled. No restoration of revoked data.
- Retain deployment, readback and recovery evidence with source and artifact identities. #1241 then repeats its D8 controls on the approved route, synthetic first, with separate approval for graph fields and hosted release. Preserve the complete #1241 acceptance including indirect disclosure, audience change and failed refresh tests.

## MET · 22.5 hours

Accept only when live, independently read measurements reconcile to the same authorized report in both a controlled board and hosted Viewer. Preserve every #257 and #259 criterion including historical controls and the #1199 handoffs. Keep the supported path, destination, currency, measurement scope and privacy approval explicit. No automatic Project 24 schema migration or live write authority.

| Child rank | Work | Hours | Native blockers |
|---:|---|---:|---|
| 10 | MAP Bind measurement fields and publication authority | 3.5 | #1199, #1313 |
| 20 | TX Publish with a durable receipt journal | 4 | MAP |
| 30 | SAFE Verify recovery and independent observation | 4 | TX |
| 60 | #257 Timing replay and board-to-view parity | 3.5 | #252, #258, REC, SAFE |
| 62 | BILL Bind provider evidence to a verified bill | 4 | #230, #1331, MAP |
| 65 | #259 Priced Cost replay and board-to-view parity | 3.5 | #230, #252, #258, REC, SAFE, BILL, #257 |

The child estimates total 22.5 agent-hours. Re-estimate each at JIT.

### MAP · Bind measurement fields and publication authority

- Recheck #1208 against the installed provider. Require unique field IDs, types, scope, currency, authority, latest sealed report, unchanged Estimate and Estimate basis, Metrics state, Report revision and value, basis and coverage for Actual, Agent Effort and Cost.
- Project 24 currently exposes four of thirteen fields. Produce a no-write comparison and refusal for missing mapping, conflicting ownership or ambiguous migration. Only enroll explicitly authorized fresh records. Preserve historical gaps.
- Confirm the owner-approved live target can meet the controlled publication contract before admitting TX. If Project 24 cannot, hold for a reviewed target or contract decision. Never substitute a fixture or silently switch board.

### TX · Publish with a durable receipt journal

- Implement the missing controlled-host adapter with exclusive authority, preimage, mapping, row, latest pin and durable append-only receipts. Every field edit and its receipt must commit together under compare-and-swap. Refuse ordinary GraphQL mutations lacking this guarantee.
- Persist intent first, mark pending, apply the owned prefix, set current last. Reject stale pins, competing writers, partial ownership and wrong currency. Readers verify the full receipt chain. Demonstrate isolated success and refusal without live user mutations.

### SAFE · Verify recovery and independent observation

- Interrupt each publication boundary, lose responses and restart. Resume idempotently or reverse only the owned prefix. Preserve the original estimate pair, journal and authority. A newer pin stops old forward replay.
- Verify authorized live readback through an independent channel, including partial, stale and rollback cases. Demonstrate the hosted Viewer rejects incoherent combinations. Retain sanitized receipts and drift reports. No in-memory-only signoff.

Timing parity #257 follows SAFE before BILL. No price or bill may gate #257. The existing M14 epic prerequisite supplies common actor identity and engagement evidence for timing as well as provider lineage for pricing.

### BILL · Bind provider evidence to a verified bill

- Bind immutable M14 participation and usage receipts to unique actor, model, assignment, attempt and invocation. Reconcile resumed observations, shared reviews, retries, versions, currency, late corrections and unknown quantities.
- Secure authorized bill evidence at a matching report and usage cutoff. Verify a positive billed example and refusal of mismatched cutoff, partial price or unsupported currency. Keep estimates and provider amounts distinct from verified bills. No exposure of raw receipts or private identities.
- #257 proves timing independent of pricing. #259 must preserve that timing baseline while qualifying live cost. Both require separate publication authority and sanitized side-by-side verification. A missing bill holds the gate.

## REL · 2 hours for decision plus 3.5 conditional hours

| Child rank | Work | Hours | Native blockers |
|---:|---|---:|---|
| 10 | DEC Decide whether to distribute the Viewer | 2 | MET, #1171 |
| 70 | #260 Optional release and operator tutorial | 3.5 | #258, #257, #259, DEC |

### DEC · Decide whether to distribute the Viewer

- Recheck master #1, supported platforms, pinned releases, maintenance owner, audience, public tutorial, channel, costs, recovery and alternatives. Record an explicit owner decision with scope. No response means hold.
- If declined, retain private instructions, retire #260 with authorized non-delivery evidence and no publication. Resolve REL as a documented decision with that exception, never a shipped release. If approved, separately authorize the exact artifacts and route. #260 retains all original installation, fallback, tutorial and digest criteria. Close REL only after verifying the chosen outcome. Master milestone ownership stays unchanged.

## Verification and handoff

Keep prior native dependencies. Replace only the declared parent edges. Maintain reverse links on planning, preserve historical decisions and verify the native graph, Project 24 fields and transitive open blocker display. Validate cycles, sibling uniqueness, ranks, inherited epic gates, and every old and new child. Use Ready for Planning for the two refined epics after accepted review. Leave unstarted children in Backlog. No blocked parent may admit work. Preserve #258 delivery evidence, partial coverage and unknowns. Do not claim implementation or price from estimates.

At pickup require accepted item-specific JIT, fresh admission, sizing, ownership, pins and authorization. Split work above four implementation hours before starting. Use isolated tests first, external-boundary integrations only within the 8% suite cap, exact CI, trusted verification, independent reviews, post-integration evidence and manual signoff. This planning change authorizes no implementation, provisioning, real-data publication, measurement writes, distribution or other epic pickup.
