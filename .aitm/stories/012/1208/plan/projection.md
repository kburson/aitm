# Controlled metrics v2 projection for #257 and #259

Use the candidate Core source and an independently approved latest sealed
`TrustedPin`. The installed legacy Core lacks this capability. The host must
bind project, story, board, item, configured currency and the complete unique
field IDs and types in `Target` to the approved mapping. Supply the live
observation as `Board`, with decimal numbers, text and absent keys for blanks.
Only positively enrolled fresh rows have provenance `new`. Preserve all other
provenance, including December 15 reconstructions. An existing measurement
without matching ownership receipts blocks migration.

| Number | Source | Text basis | Text coverage |
| --- | --- | --- | --- |
| Actual | Inclusive actual ms | Actual basis = delivery hours | Actual coverage |
| Agent Effort | Inclusive effort agent-ms | Agent Effort basis = agent-hours | Agent Effort coverage |
| Cost | Inclusive verified bill | Cost basis = verified billed plus currency | Cost coverage |
| Estimate | Original unchanged | Estimate basis unchanged | None |

Require each basis and coverage field in the schema. Keep rate estimates
and provider-reported charges in the source report. Incomplete quantities
stay blank with partial or unknown coverage. Unsupported currency or ambiguous
bills yield unknown Cost. Divide durations by 3,600,000 and round once to four
places, ties to even. Retain source values in the intent.

1. Call `aitm_github.project.metrics_preview(raw, pin, board)` for the
   preimage, proposed fields, exact inputs, mapping, report bytes and hold
   reason. Preview needs no write grant.
2. Only use `aitm_github.metrics_projection.publish(plan, host)` on an
   exclusive controlled board. Its host must implement fresh reads and
   durable atomic compare-and-swap of the entire observation including
   latest authority, mapping, row and append-only receipt journal. The
   GitHub GraphQL adapter cannot guarantee this and is unsupported.
3. The first receipt saves the intent before edits. Each subsequent receipt
   and field update commits together. Text field Metrics state goes pending
   before changing Report revision (text digest) and measurements, then
   current last. Require `current(plan, host)` for consumers. A state label
   alone cannot establish freshness.
4. After interruption, recover the saved plan from the journal and repeat
   publication or use `rollback=True` to reverse the owned prefix. Hold on
   conflicting observations or supersession. Resolve authority independently
   before further edits. Rollback retains the journal and original preimage.

### Synthetic reconciliation log

Each #1207 fixture started separately with Estimate 3.5, Estimate basis
agent-hours and empty measurements. Each preview matched fresh readback and
rollback restored the original pair.

| Fixture | Actual ms → h | Effort agent-ms → agent-hours | Cost USD |
| --- | --- | --- | --- |
| root | 18000000 → 5.0000 | 8 → 0.0000 | blank, unknown |
| child | 3600000 → 1.0000 | 8 → 0.0000 | blank, unknown |
| partial | blank, partial | blank, partial | blank, unknown |
| billed | 18000000 → 5.0000 | 8 → 0.0000 | 0.000020 |

The in-memory fixture retains the journal across simulated lost responses.
Process durability, hosted parity and live activation remain unqualified.

Receipt counts through current, including the initial intent, were 12 for root, 12 for child, 10 for partial and 13 for billed. All displayed numeric measurements had complete coverage. A fresh host recovered the saved intent after interruption and restored the original estimate pair on rollback.
