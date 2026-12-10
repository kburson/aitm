# Record story timing on planning

Use this checklist to prepare a sanitized, immutable receipt for one story. The validator reads the pinned planning tree and reports admitted inputs and evidence gaps. It does not compute Actual or Cost, publish receipts, or update the board.

1. Bind the story, phase, role, and attempt before work begins. Record any evidenced scope change before switching. Split a batch by proven story scope; keep unresolved or pre-graduation scope private until it can be linked.
2. Use the same project namespace, batch ID, pseudonymous actor and stable observation IDs on retries. An observation ID names the source observation independently of its story, phase, role, or attempt. An explicit revision belongs in a new batch and names the old receipt's exact SHA-256 in `supersedes`. Keep the old bytes.
3. Capture the evidenced UTC boundaries of agent turns, in-turn tools, explicit owner requests and responses, idle gaps, and workflow start or delivery. Keep occurrence and recording times separate. Use half-open intervals at millisecond precision. Tool intervals belong inside Actual where qualified; overlapping tool and turn intervals count once. Owner wait and idle are separate evidence. Use `null` for unknown bounds or scope and give an opaque `missing_reason` for an incomplete interval. A workflow or request/response boundary may have one endpoint. No elapsed minutes imply token usage.
4. Keep raw transcripts, provider IDs and handles, private paths, prompts, credentials, and tool output outside planning. Use an approved stable pseudonym or digest. `source` has a safe opaque `ref`, a lowercase SHA-256 in `sha256`, or both. Each observation can override the receipt's source and recording UTC when known. Its occurrence bounds must be at or before its own recording time. Coverage is `complete`, `partial`, or `unknown`. Use the `basis` field to identify the kind of verified evidence.
5. Use the same story ID in the containing journal, registration, registration scope, receipt subject, and filename. Write timing receipts with schema `aitm.story-timing-receipt/v1` and usage receipts with `aitm.story-usage-receipt/v1`. The registration kinds are `story-timing-receipt` and `story-usage-receipt`, respectively. Use an event with `v: 0`, the recording actor's kind, `provenance.route: manual-bootstrap`, and `provenance.runtime_transition: false` as shown below. An epic's receipt carries its own direct observations. Store a child receipt with its child.
6. Work in a private temporary directory outside the tracked checkout. Record the full 40-character planning commit SHA and choose an explicit UTC as-of at or after both the pinned commit time and the registration recording time. Use a complete local Git repository. The reader disables optional locks, replacement objects and lazy fetch; it refuses partial/promisor repositories and alternate object stores.

## Example: one timing receipt and its registration

These values are illustrative. Use the verified values and timestamps for your story. Save the following block as `receipt.json` with its final newline.

```json
{
  "schema": "aitm.story-timing-receipt/v1",
  "project": "aitm",
  "subject": 186,
  "batch": "example-1",
  "recorded_at_utc": "2026-11-10T22:10:00Z",
  "source": {"ref": "manual:example-checkpoint"},
  "observations": [
    {
      "observation_id": "example-source.turn-1",
      "actor": "agent-1",
      "turn": "turn-1",
      "phase": "implement",
      "role": "implementer",
      "attempt": "attempt-1",
      "kind": "agent-turn",
      "coverage": "complete",
      "basis": "verified-turn-boundaries",
      "start_utc": "2026-11-10T22:00:00Z",
      "end_utc": "2026-11-10T22:06:00Z"
    },
    {
      "observation_id": "example-source.tool-1",
      "actor": "agent-1",
      "turn": "turn-1",
      "phase": "implement",
      "role": "implementer",
      "attempt": "attempt-1",
      "kind": "tool",
      "coverage": "complete",
      "basis": "verified-tool-boundaries",
      "start_utc": "2026-11-10T22:02:00Z",
      "end_utc": "2026-11-10T22:03:00Z"
    },
    {
      "observation_id": "example-source.wait-1",
      "actor": "agent-1",
      "phase": "implement",
      "role": "implementer",
      "attempt": "attempt-1",
      "kind": "owner-wait",
      "coverage": "complete",
      "basis": "verified-owner-request-response",
      "start_utc": "2026-11-10T22:06:00Z",
      "end_utc": "2026-11-10T22:09:00Z"
    }
  ]
}
```

Hash the exact file bytes (`shasum -a 256 receipt.json`). Create `registration.json` with this event as one line. Substitute your own digest if you change any receipt bytes.

```json
{"v":0,"ts":"2026-11-10T22:10:00Z","story":186,"type":"core.evidence.recorded","actor":{"kind":"agent","harness":"codex","on-behalf-of":"authorized-operator"},"provenance":{"route":"manual-bootstrap","runtime_transition":false},"data":{"kind":"story-timing-receipt","path":"attachments/timing/example-1-186.json","sha256":"eaaa9792cd9ac45a291f1600eae46f5d70dd474e01ef541f14899605830a4915","scope":{"story":186,"project":"aitm"}}}
```

Run this command from the checkout that contains the validator. The two file paths point to your private copies.

```sh
python -m tools.story_dashboard.evidence \
  --repo "$planning_repo" --commit "$planning_sha" --as-of "$as_of_utc" \
  --receipt "$private_dir/receipt.json" --registration "$private_dir/registration.json"
```

A successful check includes the exact story, project, receipt path, schema and digest under `prospective`. Resolve any collision or incomplete scope before publication. For the example, the committed paths would be `.aitm/stories/001/186/attachments/timing/example-1-186.json` and `.aitm/stories/001/186/events.jsonl`. An authorized recorder commits the receipt and appends its event to the existing journal in **one** planning publication, with the expected branch head. A proven cross-story batch must be published together by someone authorized for every affected story.

After publication, read the branch back, verify the exact receipt bytes and registration, and rerun with the published commit and a cutoff at or after publication. Omit both file options to validate the registered tree; read the receipt list and gaps, even on exit zero. If publication is uncertain, check the exact bytes and event at the remote head before retrying. If both match, the operation is already recorded. A conflicting digest or a partially published pair needs reconciliation before a retry; never overwrite a registered path.

## Usage receipt verification

A usage receipt has the same project, subject, batch, recorded UTC, and source fields. Its `selector` fixes `project`, `report_id` (the original fixed report or sequence identity), `window_start_utc`, `window_end_utc`, `cutoff_utc`, `rate_card`, and `pricing_basis`. Its direct `usage` contains a `tokens` map of token categories to nonnegative integers and `priced_usd` as a decimal string or `null`. Record `coverage` separately. An optional `supersedes` names the earlier receipt digest. Tool runtime has no price of its own.

For a verified monitor export, embed `verification` with:

| Field | Recorded evidence |
| --- | --- |
| `operator_ref` | Safe pseudonym of the operator who checked the source and story attribution. |
| `verified_at_utc` | UTC time of verification against the pinned report. |
| `source_report_id` | Original report identity, matching the selector. |
| `source_sha256` | SHA-256 of the original private export, matching the receipt source digest when provided. |
| `verified_story` | Direct subject ID checked against the export. |
| `selector` | Exact copy of the receipt's report selector. |
| `pricing_basis` | Pricing basis from that selector. |
| `coverage` | Verified coverage for the same scope as the receipt. |
| `sanitized_data_sha256` | SHA-256 of the direct `usage` object as compact, sorted UTF-8 JSON with no trailing newline. |

The operator compares the private source with the sanitized payload and the registration. The validator checks shape and binding. The later usage projector also checks source assurance and selection before admitting Cost. An unverified receipt, a self-asserted flag, or a missing price cannot establish complete Cost.

## Assignment clock and blocked wait

Record `clock-start` at pickup with only `start_utc` and `clock-release` at release or reassignment with only `end_utc`. Use the same `turn` value for the paired assignment boundaries and use the same project, actor, attempt, phase, and role on both. That `turn` value identifies the assignment window. Use `clock-resume` and a fresh assignment window ID when the agent picks the story back up. Keep working turn IDs distinct. Use null phase or role on both boundaries for an assignment that spans phases or roles. Retain a missing release as unavailable evidence.

Record an evidenced passive wait as `blocked-wait` with both UTC bounds and `wait_reason` set to `user`, `tool`, `ci`, `review`, or `other`. The end records the resumption boundary. A scoped wait overrides the matching actor's overlapping engagement. An active assigned agent still makes the story engaged for that interval. When all assigned agents are waiting, simultaneous reasons appear together and share the same idle interval. An activity gap alone cannot prove a wait. Use `workflow-delivered` for the verified delivery time when it differs from the agent release.

Use a retained #457 session-owned receipt digest as a source when it independently supports a turn's scope and time bounds. Use separate evidence for passive waits or release when those facts are absent from the session receipt. Record only bounded, evidenced active spans as `agent-turn` observations. Where a receipt gives a broad turn envelope and no activity classification, retain the missing classification explicitly.

For clock-view cost, use the registered usage receipt with a report window covering the assignment envelope. Set `usage.cost_kind` to `verified-billed` with `verification.source_kind` of `billing-statement` or `invoice` only when the operator verifies story attribution and amount against that independent source. Bind the private source SHA-256 and hash the complete `usage` object including `cost_kind`. Use `estimated` with `usage-and-rates` when usage and pricing establish an estimate. Existing verified `api-equivalent` reports also qualify as estimates. A complete verified bill takes priority. Unresolved evidence remains Unknown in the clock view.

## Epic closeout metrics

The installed `aitm signoff` command closes an epic from Review using its current planning binding and verified aggregate delivery. It publishes `retro/Epic-aggregate-metrics.md` with the authored retrospective and close receipt in one planning operation. The receipt pins the report digest. Include direct observations with their own issue, including the epic’s own coordination. Closeout follows child links and excludes nested aggregate reports from the sums.

The cost table uses the latest dated direct `*-agent-cost.md` snapshot for each issue or its normalized turn receipts when no snapshot is available. The timing table uses close outcomes and registered timing receipts. Review runtime, observed idle, and the epic’s Planning-to-close elapsed are distinct measures. Missing evidence leaves partial amounts or Unknown.

### Estimate recorded token usage

Publish the existing `aitm-effort story-report-build` output with the story’s effort evidence. Epic closeout uses committed `attachments/effort/reports/<report-id>.json` artifacts directly. No new rate card or token receipt format is required for closeout. The Usage producer applies the pinned API rate basis at the request or turn boundary where that provider’s pricing rules can be verified.

The rollup groups estimated subtotals by provider and model, shows the priced and recorded turn counts, and links the report that pins the rate evidence. It selects the latest revision of a repeated turn and excludes conflicting attribution or counts. Missing prices, unresolved turns, and gaps in captured usage remain visible. These estimates are useful for calibration. Billed cost stays Unknown until independent billing can be attributed to the same scope.

## Delivery-time windows

Use a bounded `delivery-window` observation for a leaf when the beginning
and end of an interval and the workflow's user-block capture are verified
throughout that interval. Record the delivery agent and attempt. A complete
observation certifies the bounds and user-pause capture of that interval.
It can cover a subset of the delivery. Use a separate `workflow-start`
with phase `all-phase`, or `clock-start`, for evidenced first pickup.
A merged PR, last model event, or release of an agent does not record Done.
Use the completed transition in the story's lifecycle journal.

Use `orchestration-window` for verified direct work on an epic. These
intervals cover its own planning, orchestration and verification, including
associated tools. Keep child delivery activity on the child. A coordinator
waiting for children's delivery does not generate a second contribution.

Record entry and exit for Backlog and Ready for Planning in the lifecycle
journal. Retain them even when they occur before the first assignment. Pair
actual user blocking and unblocking with the same request identity. A
bounded `blocked-wait` with reason `ci` or `tool` identifies concurrent
same-story work that continues during a user pause. Attribute bounded
review activity to that reviewer with role `reviewer` or
`independent-reviewer`. Retain the full evidence and mark unobserved
periods as gaps. Model activity samples do not establish complete
user-pause capture.

Use basis `verified-delivery-window` or `verified-orchestration-window`
for the matching observation. Retain the source digest and an accountable
delivery or orchestration role. To qualify the epic's complete direct
contribution, record a separate `orchestration-coverage` interval with
basis `verified-orchestration-coverage`. This certifies that the
orchestration windows account for all direct epic work over that interval.
The sum of the direct windows can be zero.

A complete window also has a `capture` object. Record `first_cursor` at
the start checkpoint and `last_cursor` at the terminal checkpoint from
the enrolled producer. Capture cursors are consecutive across `records`.
Each record has a stable `id`, `cursor`, `kind`, and millisecond
`at_utc` timestamp. Use `start` and `end` at the window boundaries,
`handoff` or `checkpoint` for continuity, and `user-block` and
`user-unblock` with the same `request` identifier for an actual pause.
The projector derives the pause from those events. Retries may repeat
an identical record. A missing event, missing terminal cursor, conflicting
replay, or unmatched user block rejects complete capture.

Capture the terminal cursor independently from the retained event export.
Using the last locally retained row as the terminal cursor cannot detect a
lost final event. Qualify the producer's emitter and durable acknowledgment
path before relying on its complete window claims.
