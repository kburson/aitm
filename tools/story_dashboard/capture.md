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

## Private metrics v2 close and recovery

Use this path only from an authorized local host. Core never loads an adapter from
CLI arguments. An ordinary standalone `aitm metrics reconcile` returns
`unsupported_timing` without a host. Existing native Close and Delivery v1 keep
their original meanings. No metrics operation writes planning, closes an issue,
sends a second report to stop a clock, or writes the board.

### Before work

1. Prepare a private, access-controlled SQLite database for
   `aitm_core.metrics.store.Store`. Use one dedicated connection per caller,
   separate from the observer journal. Retain it across restarts. Bind
   `Authority`, `Journal`, `Observer` and an idempotent `Sender` from
   `aitm_core.metrics.ports`. The host owns independent source verification,
   identity mapping, chronological UTC conversion, session selection, transport
   and permission to send. Keep provider keys, paths, user messages and native
   identities outside the exchange.
2. At scoped acceptance supply `close.Binding` with the active
   `strategy.Strategy`, pinned pickup, generation, attempt, currency and one
   designated endpoint. The proof can be absent and the reviews and validations
   empty at enrollment. Authorize exact `binding.pin` bytes and each
   `encode_record(plan)` from independent enrollment and policy evidence.
   Never approve a digest simply because it was read from the journal. Call
   `service.enroll()` before dispatch. Capture pickup through the host.
   With Usage, call `MetricsHost.accept` with its selected roster and pickup
   occurrence before work. An independent observer with its own journal works
   without Usage. Do not reuse that journal for unrelated chats.
3. Supply only active revisions through each observation. Enroll the extended
   lineage at its effective boundary before new assignments. Carry prior owners,
   release and abandon facts forward and give retries a fresh assignment and
   attempt. Call `service.dispatch(occurrence)` with the observed assignment
   before forwarding work. Forward only a newly admitted assignment. If the
   host crashes after admission, check the worker independently before taking
   further action. A duplicate admission cannot authorize another dispatch.
4. Capture bounded activity, releases, explicit waits and in-flight intervals.
   For each review, validation and rerun use a separate operation and matched
   start/end. At the verification gate authorize the updated binding including
   every required operation and its independently verified passing payload
   digest, native proof digest and explicit `accept_gaps` bases. Bind
   `verification.payload` to the same native digest. Include durable capture
   gaps, including quarantines and missing pause coverage, in `capture_gaps`.
   The host must refuse a clean checkpoint when a source is disputed. Use
   `consumers` keyed by the original engagement start occurrence and only
   independently approved split digests.

### Verify and notify

The host supplies a fresh native reader returning `service.Native(raw, fact)`
from the admitted delivery record for a story, or the active `Installation`
for an epic. For an epic pin SHA-256 of the verified aggregate Close content.
The native aggregate has no implementation attempt. Its metrics attempt is the
separately enrolled pseudonym. A board state, merge or issue close is insufficient.

The following host calls use the independently authorized objects above.

```python
from dataclasses import replace
from aitm_core.cli.app import build_cli
from aitm_core.metrics.service import Service
from aitm_core.metrics.store import Store

capture = Service(enrollment, Store(connection), authority, journal,
                  observer, sender, native_reader)
capture.enroll()
# Host records pickup, admits assignments and records work and gates.
close = replace(capture, binding=verified_binding, usage=read_usage)
preview = close.prepare()
# Check expected and observed assignments, releases, streams and dispositions.
result = close.reconcile()
if result.state == "sealed":
    envelope, manifest = close.export(result.digest)
app = build_cli(metrics=close)
```

The host may expose the equivalent `metrics enroll`, `metrics dispatch OCCURRENCE`,
`metrics reconcile`, `metrics recover` and `metrics export DIGEST` commands via
the injected app. Enrollment and verification use the respective bindings above.
Review the preview before authorizing notification. Each listed gap needs its
owner and recovery route. Supply `owners` as pairs of basis and pseudonym
to delegate recovery. Otherwise the integration owner is responsible.
The preview runs the same clock and effort checks through the observed cutoff.
It exposes reasons and withholds figures until the real receipt arrives. Inspect
`undisposed` bases, including unobserved diagnostics such as approval. Recover
their evidence or obtain independent authorization for those bases in
`accept_gaps`. Run the preview again. Reconciliation refuses to notify with
any known undisposed gap.

Omit the usage callback for unsupported provider coverage. Otherwise return
`close.Usage` with the expected occurrence and invocation digest pairs,
pricing digest, cutoff and receipt digests from the independently authenticated
price result. Each row is a tuple of canonical original Contribution bytes,
the matching invocation bytes and the tuple of canonical Quantity bytes.
Use the original engagement occurrence when it is the same contribution.
A separately bounded invocation uses kind `invocation` and must be within
the assignment. Never submit a slice as another original. Authorize exact
`usage.pin(binding)` and each joined Contribution with its quantities through
the trusted pricing adapter. Estimates and verified bills remain separate.

The sender looks up the deterministic key before effects and must guarantee
idempotency. Core serializes lookup and forwarding with an immediate SQLite
transaction after the intent has committed. Keep the host journal and transport
independent of that connection. A crash releases the lock, so endpoint
idempotency remains necessary. Persist one notification Fact before forwarding. Both notification
and receipt use the key as operation, designated route, plan, scope, cycle,
attempt and SHA-256 of the frozen bytes as payload. A receipt names the
notification event in its causes. Require independent observer authentication
of `channel_ack` for a root or `handoff_ack` from the designated consumer for
a child. The sender's lookup returns the original canonical receipt, and the
host drains original facts to the journal. The observer and independent authority
must agree on every terminal producer checkpoint through its effective cutoff.

### Restart and verify readback

- Reopen the same store, authority, journal and original authorized close
  binding. Run `recover()` by the same identity. If no intent was committed,
  run `reconcile()` again. After a lost response, use authoritative lookup.
  Only proven absence permits an idempotent send. Reuse any recorded matching
  notification. Keep ambiguous lookups and missing terminal receipts pending.
  Never substitute the current time or create a new operation to retry.
  A matching authenticated prefix permits later facts, price updates and
  checkpoint growth before a proven-absent retry. Core rechecks proof, gates
  and dispositions and preserves the original outbound bytes.
- For `undisposed_gap`, inspect `result.undisposed`, `result.owner` and
  `result.delivered`. Acknowledged delivery can be held for a missing terminal
  checkpoint. Restore it and repeat recovery, or obtain a new authorized
  disposition. A held delivery with an existing intent requires a revised
  binding with `recovery_for` equal to the SHA-256 of
  `close.store.intent(close.binding.key)`. Authorize the new binding's exact
  `pin` independently. Only `accept_gaps` and `owners` may change alongside
  this link. Use `replace(close, binding=revised).recover()` and retain the
  revised binding. A retained acknowledgment prevents another send.
- For a hold, compare native proof, gate receipts, scope, route, producer
  sequences, chain heads, missing ranges and original acknowledgment against
  independent sources. Restore missing bytes and repeat recovery. Quarantine
  contradictions. New work after acknowledgment needs a recorded reopen,
  fresh pickup and a new cycle appended to the original lineage.
- Sealed indicates delivery acknowledgment. Inspect each measure's coverage,
  reason and observed subtotal separately. Corrected prices or delayed sources
  use fresh authenticated inputs and the same key. Recovery appends a linked
  report without resending. Retain earlier pins. To revert a price correction,
  set `Usage.supersedes` to the current report digest and authorize the revised
  `usage.pin(binding)` independently. An unmodified earlier manifest cannot
  replace the current revision. A missing clock checkpoint leaves independently
  verified provider values available where the occurrence attribution holds.
  Distinguish `provider_unavailable` and `invalid_usage` from `unsupported_usage` when
  restoring the adapter.
- Save the returned report digest independently. Export by that pin and verify
  the canonical envelope with `codec.decode` and a `TrustedPin` from the
  expected project, root, story, membership tree, version and saved digest.
  Compare SHA-256 of the second returned byte string with `report.manifest`.
  Check its producer heads, receipt digest and cutoffs against independent
  readback, including the original channel time. Reject mixed or stale pins.
- For board ownership, `Store.owns(project, story)` is true from enrollment.
  Map the repository and project to the independently trusted namespace.
  The standalone v1 writer must explicitly confirm `owns_v1(identity)` under
  exclusive authority at each read, including rollback. Refuse v2 ownership
  and unresolved ownership. Never assume a missing database gives permission.
  Construct `GitHubBoardWriter(transport, owns_v1=confirm_legacy_owner)` only
  when that callback checks the specific item and live exclusive authority.
  Direct field setters check again before mutation. The default writer permits
  reads and refuses writes. A read followed by a GitHub mutation alone cannot
  establish an exclusive writer.
