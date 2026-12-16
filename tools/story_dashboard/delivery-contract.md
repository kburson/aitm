# M6 delivery timing contract

`aitm.delivery-time/v1` is the `delivery` object on each `aitm.story-dashboard/v1`
story. The snapshot binds the repository, exact planning commit and UTC `as_of_utc`.
A native leaf admission publishes the same cycle metric in a paired bundle and
`aitm.delivery-source-qualification/v1` receipt. The receipt binds the
installation store, project, story, cycle, original Close, expected publication
parent, provider receipt and independent checkpoint. The original Close bytes
stay immutable.

| Data | Meaning |
| --- | --- |
| `coverage`, `reasons` | `complete`, `partial`, or `unknown`, with source or calculation gaps |
| `actual_ms` | Integer delivery milliseconds, including evidenced zero. Null whenever coverage is partial or unknown |
| `pickup_ms`, `start_ms`, `cutoff_ms` | UTC epoch milliseconds for the first pickup, first admitted work start, and final admitted Done |
| `calendar_ms` | Elapsed time from the first pickup to final Done. Reopen gaps appear here |
| `backlog_ms`, `ready_ms` | Separately observed parking time, including parking before pickup |
| `user_pause_ms` | User-only pause within the counted window, after removing concurrent tool, CI or reviewer activity and overlapping parking |
| `reviewer_ms`, `tool_ms`, `ci_ms` | Direct, role-scoped elapsed time within the measured windows. These metrics may overlap each other |
| `project`, `cycles`, `closes`, `evidence` | Project scope, ordered native cycles and Close operations, and immutable source IDs or digests |

Estimates retain their basis and provenance. Legacy effort and cost are available
as independent projections. Project 24 displays Actual in decimal hours
rounded half-even to four decimal places. The dashboard keeps integer durations.

The leaf calculation adds complete cycles and excludes gaps between them.
The aggregate calculation sums exact child Close contributions and direct
parent orchestration. The production leaf route requires an installed,
prospectively enrolled Core scope and separately observed provider evidence.
An epic needs its own admitted aggregate Close, prospective recorder roster
and independently verified exact child checkpoints before a value can appear.

The #1148 native witness uses its disposable story and cannot assign its value
to the historical tracking issue or production project. A legacy estimate,
effort figure, manually dated status, or dashboard rollup supplies no
qualification by itself.

Native aggregate admission uses the epic planning binding to register its
producer prospectively and pins each direct child's cycle. The original
aggregate Close is evaluated against its parent commit, including the
accepted documents, exact child terminal operations and native aggregate
guard. The parent producer seals against each child's separately read
checkpoint. The aggregate publication carries the exact Close, roster,
bundle and projected milliseconds.

After a controller restart, a trusted endpoint observer can recover a
managed effect using the original forwarding intent digest. The observation
retains the endpoint's actual timestamp and the recorder's later append
timestamp. Production admission independently rereads the endpoint
observation before using its time. A transport without a registered,
readable acknowledgment source holds the value.

## Optional delivery metrics v2 (#1199, #1200)

Select by explicit scope ownership and version before reading or writing.
A missing capability, pending revision or invalid pin holds that projection.
Never promote a v1 value into v2 or fall back to a v1 write for a v2 scope.

| Reader or producer | Preserved input | Opt-in v2 behavior |
| --- | --- | --- |
| #866 timing, dashboard | v1 partition and additive epic Actual | Keep the legacy label. Read root elapsed time from a separate report |
| #1141 native Close and capture | Original Close, terminal proofs, assignment clock | Reference immutable originals in the manifest. Require independent acceptance and acknowledgment |
| Usage and cost | Legacy effort, quantities and price basis | Send canonical records. Absent extensions leave their dimensions unsupported |
| Core | Existing Close path | Verify the selected report independently. Core can accept timing alone |
| GitHub and viewer | Existing fields and snapshot | Require a matching current report. Preserve Estimate and historical values |

### Time, effort and price

A scope selects one story in one project's rooted tree. Seal the plan,
assignment roster, routes and clock before dispatch. A new acknowledged
revision applies prospectively at its effective timestamp and retains its
predecessor. An actor identifies one execution stream across invocations.
An attempt identifies one try, including failures. An assignment binds the
actor to work from dispatch to release. A phase groups work under one plan
and concurrency policy. A retry gets a fresh attempt. Replay retains the
event ID, source occurrence, time and bytes.

Each cycle runs from host acceptance before work through independent
acknowledgment of the verified report on the designated channel. For an
internal child use the designated consumer's acknowledged handoff after
verification. Issue close and merge are separate facts. Reopen starts a
new cycle with a fresh pickup. Preserve earlier cycles. Use the selected
story's own boundaries even when children run in parallel.

Story #1201 owns reduction. With half-open intervals, W is the union of accepted
cycles. Gross spans first pickup to final acknowledgment. Closed gap equals
gross minus duration of W. Within W, union the measured story's Backlog and
Ready for Planning intervals as P and explicit owner blocks as Q. Union all
subtree engagement and in-flight activity as F, including CI, tools and
reviews. User-only pause U = Q minus (P union F). Actual is the duration of
W minus (P union U). Overlap between parking and work requires reconciliation.
A report has one scope-wide delivery clock. Actual, parked, user-only,
gross and closed gap use the inclusive view, no subject and the report
cutoff. Each may occur at most once. Verified Actual requires explicit
verified parked and user-only durations, including zeros. The three values
must sum to the duration of W. Missing, partial or unknown exclusions
block verified Actual. Verified values and observed disjoint subtotals
must fit the possible cycle time even when the clock is incomplete.
A cycle missing pickup supports no clock number, including zero. An open
final cycle can bound a partial subtotal from its known pickup through the
cutoff. An earlier missing acknowledgment contributes no duration. Keep
independently bounded cycles and count closed gaps only between adjacent
supported cycles with an observed acknowledgment and next pickup. Partial
gross is bounded by these durations plus these gaps. Never bridge a missing
cycle, infer pickup from the epoch or certify an incomplete clock.
Only the authorized host can certify that the underlying evidence is complete.

Child-only pauses never deduct parent time. Approval-to-ack by grant, board
Dev-to-close and post-merge validation are overlapping diagnostics.

Union positively evidenced engagement per actor before summing effort.
Within occupancy, engagement takes precedence over explicit idle waits.
Leave residual time unclassified. Unattended jobs alone contribute no
effort. Union engagement across actors for engaged wall. Overlap is effort
minus engaged wall. Engaged wall fits inside delivery and cannot exceed
the same population's effort. Positive effort requires at least one ms
of wall time. Even without a wall row, effort minus overlap must fit the
delivery window. Partial amounts constrain the minimum possible totals.
At a matching cutoff an attributed component
cannot exceed its verified inclusive total. Keep subjects and views for attributed work,
and grant identifiers for approval diagnostics. Direct includes shared work once at its narrowest
supported owner. Link consumers by occurrence. Derive descendant and
inclusive views from unique originals. Six shared rows without separate
clocks give at most one verified root and unknown child attribution.

| Six one-hour workers | Actual h | Effort agent-hours | Engaged wall h | Average concurrency |
| --- | ---: | ---: | ---: | ---: |
| Sequential | 6 | 6 | 6 | 1 |
| Three pairs | 3 | 6 | 3 | 2 |
| Together | 1 | 6 | 1 | 6 |
| Together plus concurrent half-hour coordinator | 1 | 6.5 | 1 | 6.5 |

Concurrency divides complete effort by positive complete Actual in the
same report, population, view and window at the same cutoff. Encode the
quotient half-even to 18 decimal places, allowing omitted trailing zeros.
Suppress unsafe ratios. For board hours only, divide original ms by
3,600,000 and round half-even once to four places. Preserve the input even
when 180 ms rounds to 0.0000 h.

Keep cached input, new input and output disjoint. Cache writes and reasoning
may already be included. Separate reported, estimated and billed amounts.
Bind estimates to the report's pricing digest. Preserve provider tick and
rounding rules at the contractual boundary. Only complete verified billed
amounts in the configured currency qualify for Cost. Never add incompatible
currencies, alternatives or duplicate exports.

### Canonical wire grammar

Use RFC 8785 JSON bytes with no trailing newline. Arrays preserve order.
Omit default fields recursively, including optional nulls, empty optional
lists, inclusive view and true assignment exclusivity. Fact.previous is
required even at genesis, where its only valid value is explicit JSON
null. Omission is invalid. Reject extra fields,
duplicate keys, unsupported versions and noncanonical bytes. The frozen
[Core records](../../packages/aitm-core/src/aitm_core/metrics/contract.py)
define the exact field names, enums and defaults.

- Integers range from 0 through 9007199254740991, with positive story IDs.
  UTC epoch ms only for endpoints. Preserve precision and provenance.
  Truncate finer endpoints once. Hold ambiguous order or incomparable
  clocks. Use sequence within one producer and causal references across
  producers. Reject reversed bounds and overflow.
- References match `[A-Za-z0-9][A-Za-z0-9_-]{0,95}`. Digests are lowercase
  SHA-256 hex. Use only authorized pseudonyms and codes. Paths, native
  identities, raw messages, billing evidence and durable keys stay local.
- Duration values are integers in ms or agent_ms. Token counts, money
  and ratios use unsigned decimal strings with 1–38 whole digits, no
  leading zeros except zero itself, no exponent and optionally 1–18
  fractional digits for money and ratios. Currency uses three uppercase letters.
- Complete requires verified and no reasons. Partial requires reason codes
  and permits a separate observed subtotal. Unknown requires reasons and
  no number. Equal proven endpoints permit zero. Missing endpoints never
  prove zero. Each measure has its own cutoff. The manifest pins source
  evidence, provenance, window and population for the selected report.

Story #1202 supplies enrollment, authentication, journal replay and checkpoint
comparison. Exchange adapter records as `{"kind":"Fact","record":{...},"version":"aitm.metrics/v2"}`.
The kind names the expected record type. Hash the exact canonical envelope
for a chain head. Journal enrollment takes PlanRevision bytes. Append takes
Fact bytes. Authority and Observer terminal reads return Checkpoint bytes
or no evidence. A digest alone supplies no authority.

- Scope requires project, root, story and tree digest. Parents are optional
  [child, parent] pairs within that project.
- PlanRevision requires scope, cycle, revision digest, effective_ms,
  acknowledgment digest, clock, producers, routes, assignments and
  integration_owner. Optional predecessor digest and gates retain lineage.
  Assignment requires assignment, story, actor, role and attempt. Optional
  workspace, parent, phase, predecessors, parallel_group and exclusive
  describe ownership.
- Fact requires scope, plan digest, cycle, attempt, producer, sequence,
  previous (explicit null for genesis, otherwise prior head digest), event,
  occurrence, source digest, payload digest, kind, at_ms, clock and precision.
  Optional actor, assignment, route, operation and causes bind activity,
  acknowledgment and causality. Checkpoint requires scope, plan digest,
  cycle, producer, sequence, head digest and cutoff_ms.
- Report bytes are `{"digest":"...","report":{...}}`. Hash only the canonical
  report object. Independently pin project, root, story, tree, version and
  digest. The report binds plan, calculation, cycles, manifest, cutoff,
  measures and any pricing or predecessor digest. A revision replaces no
  original evidence. Hold inconsistent or unsupported results.

The [golden examples](../../packages/aitm-core/tests/fixtures/metrics)
include a correctly hashed invalid missing-end claim and a shared batch
with one verified root hour and six children whose effort is unknown. Run
`uv run --frozen --package aitm-core python -m pytest -q packages/aitm-core/tests/unit/test_metrics_contract.py`
from the repository root to check the examples and v1 compatibility.
