# GitHub provider

Install the approved private Core 0.1 wheel and the separately verified aitm-github wheel in the same Python 3.13 environment. Enable `github` under Core's `extensions.enabled`. The installed `github doctor` command reports the selected capability. The Python API is available separately to trusted callers. Installation conveys no live authority.

## Legacy source v1

The public reader only issues anonymous HTTPS GET requests to api.github.com for kburson/ai-task-manager (1229884288). It verifies identity before inventory. It uses [issue](https://docs.github.com/en/rest/issues/issues) and [comment](https://docs.github.com/en/rest/issues/comments) responses with media type `application/vnd.github.raw+json`. No redirect is followed. M7 selects explicit issue inventories. Enumerating the whole repository is outside this contract.

```python
from aitm_github.source import NAME, REPO_ID, Predicate, Reader, Selection

scope = Selection(NAME, REPO_ID, (2171,), "2026-12-15T03:50:00Z",
                  Predicate("timing-log", contains=("Timing Log",)), page_size=1)
result = Reader(scope).collect()
```

`aitm.github.source/v1` selects a tuple of 1–10 unique positive issue numbers, UTC cutoff in whole seconds ending in Z, page size and per-issue comment limit (1–100), actor inclusion flag and predicate. Predicate v1 has a lowercase slug ID, optional inclusive start/end UTC bounded by cutoff, actor IDs, literal UTF-8 prefixes and substrings. Each tuple holds up to 16 alternatives. At least one body literal is required. Each is 1–256 bytes. Combine alternatives with OR and nonempty classes with AND. Null bodies never match. Only requested actors appear in output.

Read one inventory entry and then its ordered comment pages. Use `read()` and pass each single-use `more` cursor back to the same instance, or use `collect()` on a fresh reader. A fresh process cannot resume another scan. Honor retry_after seconds before starting a new acquisition. Unavailable means no admitted scan. Incomplete means exhaustion is unproved. Only complete permits an empty interpretation. Keep already returned page records separately. Activity after cutoff flags current bytes and does not reconstruct historical edits. A changing list may drift, even with count and page checks.

Ordered record fields are kind, repository_id, issue_id, number, url, created_at, updated_at, after_cutoff, present, body_sha256. Issues append title, labels in source order, state, state_reason and closed_at. Comments append comment_id. Optional actor_id is last. Bodies are exact decoded UTF-8 including newlines. Null yields absent and a null digest. Empty is present. SHA-256 is lowercase hex over body bytes, exact response bytes for pages, or RFC 8785 JSON for record metadata, predicate, selection manifest and receipt. The selection includes both field orders. Page zero is issue metadata, with PR exclusions. Subsequent pages count in-cutoff comments evaluated and selected separately.

`Reader(scope).receipt(source_revision, wheel_sha256, source_tree)` requires a complete scan with a match. The sanitized `aitm.github.receipt/v1` binds acquisition time, scope, hashes, locators, IDs and coverage. M7 must independently authenticate the published canonical receipt digest, verify the actual wheel and source pins, and call `verify_receipt(proof, trusted_sha256, scope, source_revision, wheel_sha256, source_tree)`. Preserve selected records and bytes under M7's own storage policy for exact replay. The capability receipt cannot reconstruct discarded content. No PRs, other comments, approvals or edit history are admitted.

The receipt header records schema, capability, version, source_revision, source_tree, wheel_sha256, selection, request_sha256, repository_sha256, UTC acquired_at, cutoff_rule, status, covered, unsupported and replay. Each ordered page binds path, number, issue_id, page, response_sha256, predicate_id, version, predicate_sha256, evaluated, selected, excluded_pr, rows, post_cutoff, expected_comments and ordered record_digests. Records bind kind, issue_id, id, url, body_sha256, record_sha256 and after_cutoff. Reason codes distinguish permission, rate-limit, missing, redirect, transport, identity, invalid-page and cursor. Start a fresh acquisition after interruption.

## Private host qualification in 0.2.0

For an original 0.1.0 legacy receipt, also pass `expected_version="0.1.0"` to the verifier. Keep the original wheel and source pins.

The host is a trusted coordinator integration for disposable, private GitHub.com fixtures. Import and discovery perform no I/O. The coordinator supplies a Scope with independently approved repository name and numeric ID, Project number and node ID, actor and six field IDs. Only names matching the `aitm-m2-524-` test prefix qualify. Use a separate credential context restricted to the fixture.

```python
from aitm_github.host import Host, configured
from aitm_github.githost import GitHub

host = Host(scope, exchange, claim)
host.check()
with configured(GitHub(host)) as provider:
    target = provider.default_branch(scope.repository)
    observation = provider.fetch_candidate(target)
```

Both enabled Core factories resolve the contextual instance. The coordinator owns authentication, fixed API origin, timeouts and response limits. Its exchange(method, relative_path, json_or_none) returns decoded data or raises Failure(status, normalized_retry_headers). The trusted claim(key, request_digest) must authorize only an approved effect and durably consume it once before returning True. Persist across crashes. Reconcile uncertain outcomes by exact reads. Respect retry delays. Never resend using a fresh key to resolve uncertainty.

Identity recovery requires a unique issue marker and actor. Project writes require a published owner plan and observed snapshot at each stage. Only one writer may operate on these fields. A concurrent manual edit can race the final read because GitHub offers no atomic conditional field write. Stop on conflict. Protection reports manual whenever bypass, layering or plan support is uncertain.

The coordinator pins Binding and Check separately and supplies authenticated job log evidence. When GitHub clears the Actions PR list after landing, pass the previously verified ReviewResult from trusted storage as `prior` to bind. Fresh workflow, job, check, merge parents, tree and tips must still agree. Missing, ambiguous or expired evidence cannot qualify. Only the controlled two-parent fixture is covered.

Broker proposals model changes in memory. There is no governed write registration, token fallback, production Project synchronization, public release or automatic protection setup. Activation requires M3 and #1176.

The coordinator discovers the Project by owner login and number and pins its title, node ID and field IDs before passing Scope. An unbound factory raises typed Unavailable("host-unbound"). For edge mutations inspect EdgeResult.status and retry_after. Unknown coverage represents unavailable cost. Recovery in broker.recover requires a trusted fixture with the observed numeric PR ID and original proposal marker. It only observes the exact pinned PR and matching refs. A missing API route or ambiguous listing leaves a hold. The live coordinator draft uses a separately pinned fixture marker. No Core ordered authorization is issued. Calling dispatch without qualification raises Unavailable because the Core dispatch protocol has no refusal return type.

## Controlled metrics v2 projection for #257 and #259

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
rollback restored the original pair. Digests below identify local fixtures
by prefix. Verification used the full digest.

| Fixture and report | Actual ms → h | Effort agent-ms → agent-hours | Cost USD |
| --- | --- | --- | --- |
| root 703a0a6a2cef | 18000000 → 5.0000 | 8 → 0.0000 | blank, unknown |
| child 7568b6e9cbe2 | 3600000 → 1.0000 | 8 → 0.0000 | blank, unknown |
| partial 2d030bb0ecfb | blank, partial | blank, partial | blank, unknown |
| billed bdd8867d23f7 | 18000000 → 5.0000 | 8 → 0.0000 | blank, unknown |

Receipt counts through current, including the initial intent, were 12 for
root, 12 for child, 10 for partial and 12 for billed. All displayed numbers
had complete coverage. The billed fixture retains 0.000020 USD in its source
at usage cutoff 25 ms. The report cutoff was 18,000,010 ms. A separate
unit control with both cutoffs at 540 ms read back 0.000020 USD as complete.
A fresh host recovered the saved intent after interruption and restored
the original estimate pair on rollback.

The in-memory fixture retains the journal across simulated lost responses.
Process durability, hosted parity and live activation remain unqualified.

### Read-only public issue links

An installed caller can use `aitm_github.backlog.public_issue_urls(issuer, approved, repository, issues)`.
The trusted coordinator pins the GitHub BacklogIssuer (owner/repository and decimal
repository database ID) and an ordered tuple of approved (number, issue node ID)
pairs independently of the observation. It authenticates a fresh GitHub response,
checks anonymous visibility and redirects, and supplies these exact projections:

- A repository dictionary with nameWithOwner, databaseId, url, visibility, isPrivate and isArchived.
- An ordered tuple of issue dictionaries with __typename, id, number and url.

The function returns a tuple of canonical GitHub.com URLs or raises ValueError for
a mismatched batch. It performs no I/O and cannot prove the provenance or freshness
of supplied observations. It grants no host access or publication authority.
The disposable private host restrictions still apply.

## Governed PR operations

An installed coordinator can opt into the version 1 ordered adapter by providing
`ordered(operation, expected)` on its authenticated session. Return an
`aitm_github.ordered.OrderedBinding` for the selected installation and policy,
or return `None` to refuse. The binding supplies the Core invocation and managed
authority, pinned host, distinct writer, reviewer and CI actor IDs, and a trusted
broker. The session selects the operation from verified state. Treat command
arguments only as expectations. Keep credentials outside the provider.

The adapter projects ready, push, refresh-source and retarget through Core's
ordered effect authority. The host must verify the admitted intent including
all proof references and holds. Qualification is a repeatable read of a stable
grant with an opaque reference and integer Unix expiry. The broker must
atomically match the published claim, grant, current PR, refs, policy, evidence,
stop state and proposed effect, consume once and durably record attribution.
Refuse if those predicates cannot be enforced. Surface an unknown send outcome
as an I/O error. Reconcile only from fresh authenticated evidence of the exact
recorded send and result. A recovery invocation has no dispatch authority.

The package supplies no live broker, account switch or default credentials.
The disposable host remains restricted to its fixture namespace. Installation
alone grants no write access. Legacy publication, redraft and merge remain
unavailable. Live qualification is tracked in #1176.

### Local readiness coordinator

An operator can mount a single readiness invocation with
`aitm_github.local_ready.Session` and `adoption.authorized_session`. Other
operations and unmounted writes remain unavailable through this path.

1. Keep the ledger at a stable absolute path inside an operator-owned private
   directory outside the checkout. Initialize it once with `Ledger.create()`.
   Never replace or roll back the database to resume a send. Preserve the
   operator's grant and the independent host journal for recovery.
2. After Core admission the independent operator checks the exact intent,
   installation, build, policy, workflow, session, attempt, actors, evidence
   and host pins. Issue a `Permit` with `Ledger.issue` only for an authorized
   draft-to-ready transition. Keep issuance separate from the invoking agent.
   Supply live operator attestation independently of command arguments.
3. Bind the installed policy and managed authority to the invocation and
   provide a trusted `ConditionalHost`. It must authenticate the published
   claim, bind current CI and review evidence, check all pins, stop and
   revocation at the actual conditional write, and durably attribute the
   receipt. An ordinary GitHub API call cannot supply these guarantees.
   This package ships no live implementation or default credentials.
4. Reservation is permanent. Revocation fences new reservations and retains
   evidence. A crash after reservation, even before delivery to the host,
   requires read-only reconciliation through a fresh authorized session.
   A missing attributable receipt leaves the operation pending. Never
   reissue or reset a spent permit. Treat ledger loss as a recovery incident.

This cooperative local profile assumes trusted operator storage, clock and
callbacks. It provides no OS isolation against other processes on the Mac.
The SQLite transaction serializes local sends only. Live qualification and
production activation remain separate decisions.

### Controlled provisioning

An operator can mount a single-use `provision.Session` for installed Core
create or reconcile. The operator supplies an independently pinned permit,
managed authority and conditional port. The port must authenticate current
pins and enforce protection, stop, ownership, target and dispatch uniqueness
at the write itself. A preflight followed by an unconditional write is unsafe.

Create requires an empty reservation. After response loss, mount a fresh
reconcile session for the exact retained incarnation. Previously sent effects
are observation-only. A newly sent draft requires a settled branch matching
the independent creation journal and current readback. Missing proof leaves
work pending without cleanup. This adapter supplies no live GitHub transport
or production grant.

### Controlled retirement

Mount a new `retire.Session` for each installed Core retirement invocation,
using the terminal principal and the exact retirement intent digest as the
operation ID. Supply a trusted RetirementAuthority with current branch
ownership checks. Keep the retirement attempt stable across restarts.
Only abandonment and verified delivery without local worktree effects are
supported. A delivered PR remains merged.

The operator port must authenticate current grants, terminal evidence,
control and ownership. It must enforce every condition at the mutation
and preserve an independent journal keyed to the original dispatch.
For a sent close, a closed PR alone cannot identify the actor. For deletion,
a missing ref alone cannot identify the deleted incarnation. Return no
observation on name reuse or uncertain continuity. Never replay an
outstanding request. This adapter provides no live transport.

### Configured first delivery

This opt-in Python adapter has no default destination, account or authorization.
An installation operator supplies a frozen `configured.Destination` from the
active project and a trusted `configured.Operator`. Use one `Route` per
approved operation. Pick the primary or bot explicitly and use a different
authenticated reader. Keep credential resolution and signing keys outside
project files. The operator must check the active remote URLs, refs, policy,
workflow, operation, subject and account on each call. Never retry a mutation
or follow redirects. Return sanitized errors only.

- Pass `configured_issues.IssueHost(route).issuer(intent)` as the appropriate
  Core main draft or plan-entry issuer. Core assigns the invocation ID.
  The approved source and target remain fixed. Use `link` only for the
  admitted sole child. The independent reader must confirm parent Dev from
  current published Git and board evidence.
- Use `configured_board.Board(route, number, issue_node)` for membership and
  an authorized Status transition. Map fields by ID and type. For an
  issue-backed Disposition supply its separate issue-field ID and a readable
  witness issue on the same board with that field populated. Pin its GraphQL
  option IDs. Verify size, estimate and manual PR links separately. Unknown
  blockers require reconciliation outside this path.
- Return `configured_close.Close` from the authorized session coordinator.
  Its native source implements Core hosted receipts, authorization, drift and
  native observations. It must check the exact subject, revision, graph,
  approvals, cost, child evidence and publication independently. Terminal
  readiness requires all ordered checks and current native and board proof.
  Automatic Status changes during closure conflict with this two-step route.

Sign canonical JSON SHA-256 fingerprints using separate trusted keys for
readback and authorization. Each reader response binds a fresh nonce, the
destination, operation, reader, request and result. GET and GraphQL reads
must be fresh, complete and authenticated, including pagination. A null
parent means confirmed absence only. Receipt answers require durable evidence
of the specific claimed dispatch and its attributable resulting state. A
matching value alone is insufficient. Keep permits, prior and intended
values, claims, service receipts and readbacks durably across restarts.
The operator must atomically consume each claim once and fail closed on
unavailability. An uncertain claim allows observation only.

Issue closure and supported field changes require explicit exclusive
ownership for the bounded interval, verified native facts, exact prior
state and an independent audit after publication. These are unconditional
GitHub writes. An external edit can be lost between comparison and send.
Never infer authority from configuration or test results. No credentials,
live grants, automatic activation, PR mutations or migration are supplied.

For initial graduation recovery, pass `configured_reader.Reader` separately
to Core as `projection_reader` on resume. Give its operator only authenticated
read access. Pin the original Grant with the installed routing digest and
the publication's operation ID. Use that ID for the membership and initial
Status route. Require the issuer's signed acknowledgement of the two
ordered GraphQL payloads and the revision digest over publication, item ID
and Status version. The version covers the complete observed field row,
including its update timestamp. The reader checks fresh Git corroboration,
the two claim receipts, the issuer signature and the original Backlog
membership. Missing or stale evidence keeps the projection pending.
