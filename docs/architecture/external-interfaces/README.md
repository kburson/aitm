# External interface inventory

This is the C01 inventory for [story #646](https://github.com/kburson/aitm/issues/646).
It describes trunk at `fc956f6194acba5db88828796286235606cdc582`, after
[PR #698](https://github.com/kburson/aitm/pull/698) added seven Usage unit cases.
The [accepted design](https://github.com/kburson/aitm/pull/644) and
[delivery plan](https://github.com/kburson/aitm/pull/697) govern the migration.
The inventory assigns work and proof. The adapters, tests, gates, and catalog
retain their current behavior in this story.

## Source and test indexes

- [Call inventory](calls.jsonl) groups source locations by file, containing
  symbol, interface, owning story, and current disposition. Each source
  occurrence has a line number and operation at the pinned trunk. Join
  `story` to the witness inventory to find existing tests for that slice.
  A matching story is a candidate proof owner. Read the named assertion and
  fixture before attributing interoperability to a specific caller.
- [Witness inventory](witnesses.jsonl) includes all 15 Core integration IDs,
  all 554 integration-tagged catalog IDs, and the standalone TIA Git witness.
  Parameterized IDs are given as collected. Each row has its current lane,
  observed macOS collection membership, host eligibility, proposed treatment,
  owning story, and assertion to preserve. Split conditions identify native
  evidence that must survive conversion of surrounding workflow assertions.

The source inventory is a conservative static snapshot. It walks tracked
package and tool Python syntax, resolves import aliases, records recognizable
process, filesystem, metadata, socket and database operations, and identifies
Git and GitHub wrappers by call shape. It scans workflow run blocks, action
references, the scheduled shell helper, and top-level Makefile recipes. The named board/advisory
operations come from the [#631 inventory](https://github.com/kburson/aitm/issues/631)
and were located in the pinned source. Logical wrapper calls, type declarations,
receiver-indirect candidates and unresolved invocation blocks have explicit
dispositions. These are source review inputs. They are neither a confirmed
bypass allowlist nor counts of actual executions. Dynamic receivers, executable
selection, transitive imports, shell expansion and descendants require the
following owner to validate the call path. #645 and #647 own that enforcement
and must resolve ambiguity before allowlisting any symbol.

## Boundaries to preserve

| Surface | Current witness and limit | Delivery owner |
| --- | --- | --- |
| Git local reads and refs | C08 preserves linked checkout bytes and index. Standalone TIA reads exact tree and blob bytes. C24 applies exact patch bytes. Current proof uses installed local Git. | [Core reads #648](https://github.com/kburson/aitm/issues/648), [ref/worktree #650](https://github.com/kburson/aitm/issues/650), [patch #651](https://github.com/kburson/aitm/issues/651), [TIA #654](https://github.com/kburson/aitm/issues/654) |
| Git transport | #631's bare-file experiment is reference evidence. Production fetch and lease witnesses still need a typed-call proof. File remotes give zero HTTPS or SSH qualification. | [Fetch #649](https://github.com/kburson/aitm/issues/649), [lease #657](https://github.com/kburson/aitm/issues/657), [Usage publication #653](https://github.com/kburson/aitm/issues/653) |
| Filesystem and watch | Existing macOS ACL/watch, Linux-only inotify and atomic publication cases have separate host requirements. C06 currently contends across threads. Core export mixes filesystem byte/mode evidence and manifest behavior. Windows evidence is portable package and exact byte output. | [Core locking #659](https://github.com/kburson/aitm/issues/659), [capture #660](https://github.com/kburson/aitm/issues/660), [ACL #661](https://github.com/kburson/aitm/issues/661), [watch #663](https://github.com/kburson/aitm/issues/663), [portable Windows #664](https://github.com/kburson/aitm/issues/664) |
| REST and GraphQL | Board tests mock GitHub. Most verifier tests replay API documents. Offline attestation uses a separate signed fixture. Current Actions requests are operational evidence for the paths exercised. Dedicated authenticated REST and GraphQL target evidence is open. | [Transport #667](https://github.com/kburson/aitm/issues/667), [attestation #674](https://github.com/kburson/aitm/issues/674), [REST #675](https://github.com/kburson/aitm/issues/675), [GraphQL #676](https://github.com/kburson/aitm/issues/676) |
| Hooks, processes, uv and packaging | C12 directly launches a generated hook with seeded Git facts. It leaves real Git callback semantics open. C34 qualifies the installed uv adapter with a hash-locked loopback wheel and an offline rebuild. C35 verification policy uses fake runtimes. Retain the actual child, installed wheel and entry-point checks for their named contracts. | [Process #679](https://github.com/kburson/aitm/issues/679), [hooks #680](https://github.com/kburson/aitm/issues/680), [uv #681](https://github.com/kburson/aitm/issues/681), [packaging #682](https://github.com/kburson/aitm/issues/682) |
| Containment, IPC, clients | C36 is native macOS. C37 has a capability-refusal path, so a required Linux witness must report actual Bubblewrap use. Usage wire tests exercise Unix sockets. Saved provider events do not qualify live client behavior. | [macOS #683](https://github.com/kburson/aitm/issues/683), [Linux #684](https://github.com/kburson/aitm/issues/684), [IPC #687](https://github.com/kburson/aitm/issues/687), [clients #689](https://github.com/kburson/aitm/issues/689) |
| SQLite | C18 currently mixes WAL replacement and busy/corrupt database behavior with index fallback policy. Usage ledger and journals retain actual migration and rollback evidence. | [Core index #691](https://github.com/kburson/aitm/issues/691), [ledger #692](https://github.com/kburson/aitm/issues/692), [journal migrations #693](https://github.com/kburson/aitm/issues/693) |

The runner-owned mechanism candidates are limited to pinned GitHub Actions
for checkout, Node and uv setup, artifact transfer and attestation, plus
provider installation and supporting shell steps. Checkout and bootstrap
establish the runner input. Artifact upload/download and attestation use
platform protocols, with separate proof from exact signed jobs and approved
pins. A native action reference does not exempt its AITM-supplied input
selection, digests, trusted provenance or endpoint requests. In particular,
the `gh api` bootstrap blobs, attempt/job and artifact readback, and
planning relay remain AITM-owned calls. #673, #677 and #678 own their cutover.
The signer stays checkout-free. Scratch and validation commands grouped
with runner mechanisms are candidates until their caller and authority are
verified by the owning story.

## C34 uv successor assertions

- `test_c34.py::test_uv_locked_prepare_and_offline_rebuild` is the native
  contract. The lock bootstrap has a separate cache, the first installation
  must request the wheel from loopback, and the second starts with an empty
  target and the populated installer cache. The origin remains live and counts
  HEAD and GET during the rebuild and an empty-cache refusal. Both environments
  import the exact fixture value, and no source or worktree .venv is created.
  This qualifies the installed uv and Python on the observed host and local
  wheel endpoint. The renamed node uses the shard planner's unmeasured weight.
- `test_provision_workflow.py::test_prepare_cli_keeps_shared_planning_and_reports_offline_evidence`
  preserves policy denial and explicit offline retry evidence, the exact JSON
  receipt fields, and separation from an unadopted shared planning update.
- `test_provision_workflow.py::test_offline_provision_requires_readable_exact_installer_cache`
  preserves denied and explicitly offline cache decisions, corruption refusal,
  and the current environment receipt after verified reuse. The exact cache
  hit avoids staging or another uv run in
  `test_provision_reuses_exact_cache_without_staging_or_sync`.
- `test_provision_workflow.py::test_provision_discards_unaccepted_stage_without_publishing`
  preserves cleanup and the absence of a published receipt after a partial
  installer failure. `test_validate_environment_rechecks_receipt_and_current_identity`
  covers changes to the uv tool, lock and policy identities. The on-disk
  dependency inventory differs after modified bytes in
  `test_provision_storage.py::test_cached_refuses_stale_or_invalid_readback`.
  `test_installer_marker_binds_artifact_inputs_across_policy_changes` preserves
  the installer cache identity across the change from allow to deny while
  environment receipts remain policy-bound.

## Scheduled sweep advisory test successors

Story #855 reconciles the catalog with the fake-backed tests introduced in
story #671 at `b4badc0f9`. The retired cases covered body-only issue updates
and cached attempt status handling.

| Retired case in `test_scheduled_sweep_flag.py` | Executable successor in `test_github_transport.py` |
| --- | --- |
| `test_patch_only_sends_body_through_the_existing_github_client` | `test_sweep_issue_update_replays_only_the_bound_body_and_reads_it_back` asserts the exact bound issue endpoint, body-only PATCH, reply limit, and readback. |
| `test_cached_attempt_lookup_distinguishes_missing_from_unavailable` with HTTP 200 | `test_sweep_original_attempt_distinguishes_missing_from_unexpected_replies[provider_reply0-expected0]` returns the decoded attempt from the exact attempt endpoint. |
| Same cached attempt case with HTTP 404 | `test_sweep_original_attempt_distinguishes_missing_from_unexpected_replies[provider_reply1-None]` treats the failed HTTP 404 response as an absent attempt. |
| Same cached attempt case with HTTP 403 | `test_sweep_original_attempt_distinguishes_missing_from_unexpected_replies[provider_reply4-hold]` preserves the hold for an unavailable attempt. |

`test_publish_requires_actions_token_before_constructing_writable_store`
also enters the catalog as a fast unit test. It uses fake credentials and a
fake provider to verify refusal with only `GITHUB_TOKEN`, then verifies
construction of the bound writable store when `GH_TOKEN` is supplied.

## Sync recovery receipt successors

Story #764 uses the Core state filesystem for the named conflict export directory and
the pending publication receipt. The adapter preserves sorted JSON, a trailing
newline, exact conflict bodies, and the existing receipt names and retry order.

- `test_c06.py::test_durable_state_writes_preserve_exact_bytes_and_surface_fsync_failure`
  is the F02 native witness for exact read and replacement bytes. It also requires
  exclusive recovery directory creation and receipt removal, covers both
  missing-file modes, and checks that directory sync failures surface.
- `test_sync_recovery.py` exercises the selected filesystem with fakes. It
  verifies the conflict receipt bytes after exporting the bodies, legacy
  pending records, stale binding refusal, readback after an interrupted pin,
  and distinct preview, pending resolution, and verified resolution behavior.
  The existing C22 and C74 workflow tests retain the exact local and shared
  conflict body assertions.

## Collection reconciliation

Fresh collection used macOS arm64 and Python 3.13.9. The local PATH Git
reported 2.42.1, and the standalone TIA witness selects Apple Git from
`/usr/bin`, observed as 2.54.0. The Core duration catalog records Linux
Ubuntu 24.04 with Git 2.56.1 and Python 3.13.9. These are version observations,
not a claim of a supported version interval. Collection alone gives no
runtime, timing or live credential proof.

- Core collected 1,510 nodes, with 15 integration nodes. The set of 15
  matches every key in the Core hosted duration manifest.
- The fresh macOS sweep collection was 1,787 Usage, 778 CI tooling,
  13 board, 61 dashboard, and 15 native nodes. All eligible catalog
  nodes collected. The sole extra was
  `test_tia_git_adapter.py::test_native_tia_git_adapter_reads_one_seeded_endpoint`.
  The checked-in catalog has no row for it, so exact macOS sweep assignment
  currently refuses the extra ID. [#654](https://github.com/kburson/aitm/issues/654)
  owns adding it as a real adapter witness and qualifying the host assignment.
- The 554 catalog-tagged integration IDs include three Linux-only Usage IDs.
  Native Darwin files can collect on Linux while their runtime cases skip.
  Catalog inclusion, collection membership and runtime eligibility are
  distinct. The Linux projection below uses checked-in assignment rather than
  a fresh Linux collection.
- No cases are marked redundant yet. The first pass proposes 445 fake-backed
  behavior cases, 119 real-runtime contract candidates, and six packaging
  smoke candidates. Keep current tests until the proposed successor is
  verified, including native assertions inside mixed nodes. These rows do not
  set the final number of real tests.

| Existing floor scope | Existing unit / integration | Existing unit share | One-for-one move forecast | Forecast unit share |
| --- | ---: | ---: | ---: | ---: |
| Core observed collection | 1,495 / 15 | 99.01% | 1,498 / 12 | 99.21% |
| Usage macOS observed product | 1,659 / 128 | 92.84% | 1,714 / 73 | 95.91% |
| Usage Linux catalog and installed CLI smoke | 1,661 / 132 | 92.64% | 1,716 / 77 | 95.71% |

The scenario preserves a successor for each proposed behavior-only
conversion. It assumes no new tests, deleted witnesses, or split nodes.
It keeps the unchanged 92% floors and strict Core integration ceiling
below 8%. At the existing counts, Usage can add at most 16 macOS or 12
Linux integration nodes with no concurrent unit changes before crossing
the unit floor. Count changes on the exact candidate before each merge.
The existing shard planner also requires nonempty Core integration lanes,
even if the final runtime suite needs fewer tests.

[#627's retained qualification](https://github.com/kburson/aitm/pull/628)
observed 18 total macOS and 17 Linux Git starts across C08, C24 and TIA
and zero workflow starts. This inventory does not rerun or replace that
trace. #694 owns counting all required qualification lanes with the
per-witness and 100-start aggregate limits. Operational Git activity and
test-observed launches require separate evidence.

For a refresh, collect Core with its installed environment and the
`tools.ci.unit_test_floor.collect` observer. Collect the five non-Core profiles
using `tools.ci.category_sweep.collect_profiles` at an exact clean source.
Compare eligible catalog rows to the observed node set and verify Core
duration keys against the observed Core integration nodes. Inventory call
locations against the same source pin. Retain current floor values from
`tools/ci/unit_test_floor.py` and `tools/ci/core_shards.py`.
