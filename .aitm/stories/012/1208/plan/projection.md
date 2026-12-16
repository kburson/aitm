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

Require the original finite Estimate and nonblank Estimate basis, and each
measurement basis and coverage field. Preserve field identity independent of
the order of values in a read. Keep rate estimates
and provider-reported charges in the source report. Incomplete quantities
stay blank with partial or unknown coverage. Unsupported currency or ambiguous
bills yield unknown Cost. Require each measure cutoff to match the report
cutoff. An earlier usage watermark may establish a verified source bill,
but leaves board Cost blank with unknown coverage. Divide durations by 3,600,000 and round once to four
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
4. After interruption, recover `host.read().history[-1].plan` and repeat
   publication or call `publish(plan, host, rollback=True)` to reverse the
   owned prefix. Even an intent without edits needs a release receipt.
   Rollback retains the journal and original preimage.
5. A newer pin prevents forward replay of an old plan. With the same scope,
   mapping and exclusive grant, roll back the interrupted prefix, then take
   a fresh preview of the latest sealed report. The receipt of a reversed
   correction preserves its link as a possible predecessor. If the old
   publication already finished, preview its successor directly. Hold on
   conflicting edits, scope changes or loss of exclusive authority.

### Synthetic reconciliation log

Each #1207 fixture started separately with Estimate 3.5, Estimate basis
agent-hours and empty measurements. Each preview matched fresh readback and
rollback restored the original pair.

| Fixture | Actual ms → h | Effort agent-ms → agent-hours | Cost USD |
| --- | --- | --- | --- |
| root | 18000000 → 5.0000 | 8 → 0.0000 | blank, unknown |
| child | 3600000 → 1.0000 | 8 → 0.0000 | blank, unknown |
| partial | blank, partial | blank, partial | blank, unknown |
| billed | 18000000 → 5.0000 | 8 → 0.0000 | blank, unknown |

Receipt counts through current, including the initial intent, were 12 for
root, 12 for child, 10 for partial and 12 for billed. All displayed numbers
had complete coverage. The billed fixture retains 0.000020 USD in its source
at usage cutoff 25 ms. The report cutoff was 18,000,010 ms. A separate
unit control with both cutoffs at 540 ms read back 0.000020 USD as complete.
A fresh host recovered the saved intent after interruption and restored
the original estimate pair on rollback.

The in-memory fixture retains the journal across simulated lost responses.
Process durability, hosted parity and live activation remain unqualified.
