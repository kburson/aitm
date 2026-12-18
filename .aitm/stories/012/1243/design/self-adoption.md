# #1243 · AITM self-adoption and housekeeping activation

## Outcome and authority

Before the next delivery wave, qualify the installed CLI on an approved pilot outside the bootstrap set. Prove all fourteen guards, publication and readback there. After activation apply the same requirements to later native AITM work before recognizing delivery, with all guards passing before native Done. Keep #1243–#1249 on the manual bootstrap route through closeout. A GitHub edit is an observation. It cannot grant delivery authority. Scope is kburson/aitm, trunk, planning and kburson’s private Project 24. This planning decision authorizes no installation, production cutover, policy relaxation, new field options, public release or bulk repair.

P1 under #1, ahead of the next wave regardless of later rank edits. Track mutable rank separately in the project readback. #1244 qualifies the build. #1245, #1246 and #1247 can proceed concurrently on that baseline. #1248 integrates all three. #1249 owns qualification and the controlled switch. Allow 44 preliminary implementation agent-hours across the six children, excluding reviews and access delays. Re-estimate at refinement. Keep #1238 independent. #1176 retains authority over governed PR mutations. An already approved manual merge may supply independently verified proof while automated PR control stays disabled.

## Starting evidence

At trunk bcd4add84 the #1237 library and controlled adapter exist. The active private build 0edce47af26f lacks housekeeping. No root policy is committed. The read-only preview at planning bd2810a95 found 82 cutover findings across 40 stories and 52 issuance findings, 134 findings across 92 distinct stories in total. These are diagnostics, never migration inputs for a later tip. The new stories and every later planning edit invalidate that preview.

## Committed configuration

This owner-requested change supersedes the #1237 restriction against new configuration files solely for the two committed root policies below. Existing installations without these files keep .aitm.toml and configurable guard sets. No new policy format or account-level override.

Ship both complete root policies, `aitm.default.toml` as the reusable example of how AITM runs and `aitm.user.toml` as its actual override. Both must work with the committed workflow and review policy. Use distinct explanatory comments and TOML table order, leaving parsed settings identical. Demonstrate a different valid value only in an isolated selector test. No tokens, local paths or credentials. AITM's two variants require the same identity, mandatory protections and all fourteen checks. Other installations retain configurable guard composition.

Resolve once per admitted code tree. A present user file replaces the entire default. No key merge. With no user file choose the default. With neither, preserve existing `.aitm.toml` installations and their original proof rules. With none, only explicit initialization may propose configuration. Preserve legacy init for unrelated installations. Treat a present unreadable file, invalid TOML, incomplete schema, symlink, directory, submodule or ambiguous path as a hold, even if a lower choice works. Ignore working-tree edits. A missing required setting cannot inherit from a lower file. Reject routing or authority changes until the existing reconciliation process authorizes them.

Record the selected path, exact blob, applicable higher-priority absence, code commit/tree, workflow path and digest, review policy and effective policy digest. Validate both committed examples in CI, including a tree without the override. Runtime reads only the selected policy and its references. An edit to a shadowed file changes the tree without changing effective settings. Adding or deleting the override requires fresh validation even with identical bytes. Old receipts always replay against their original inputs. Pin setup, migration, recovery, candidate verification, installed commands and any independent readers consistently.

## Native adoption

Install privately side by side, retain launcher targets, Usage storage and session ownership, verify distribution origin outside the checkout and test reversal. Rebuild the final integrated candidate before activation. Inventory legacy events, relationships, identities, worktrees and evidence at a named tip. Classify each finding as repaired with evidence, explicitly permitted deviation with scope and owner, or unresolved. Preserve originals, unknown actors, chronology, archived reviews and training exclusions. Never invent terminal events. Require no unresolved cutover blockers and no unqualified issuance for the activated scope. Keep excluded stories fenced and prove they cannot enter a required child roster or bypass a dependency.

Rehearse on isolated refs before touching shared state. For live execution fence writers, drain sessions and reconcile pending operations. Freeze planning, pin code and planning refs and retain recoverable snapshots. Keep preparatory receipts outside frozen inputs. Refresh the declaration and approvals when either input changes. Use expected-tip publication and confirm shared ancestry and independent readback. On ambiguity stop issuance, probe by operation ID and preserve both histories. Before publication restore local pointers. After publication use a reviewed forward repair preserving every intervening write. Never force-push shared history.

## Evidence and lifecycle

Bind observations to installation, repository, project and field IDs, issue and item, cycle, generation, source and policy revisions, cutoff and authorized intent. Use fresh independent reads. Project 24 ID PVT_kwHOABCEY84Bq1hZ has an issue-backed Disposition field 444515137, issue field 49931193. Use GET /users/kburson/projectsV2/24/fields as the authority for option IDs and names. Implement live_housekeeping.list_project_fields through the authorized pinned REST transport. Follow same-origin, same-project Link rel=next pages until exhausted. Reject loops, ambiguous pagination, failed pages and malformed bodies. Flatten response arrays and require exactly one matching field by id, node_id, project_url, issue_field_id, name and data_type single_select. Map each options[].id string to its name.raw and require the exact seven pairs below. Verify identity, type, completeness and uniqueness. Hold activation until the installed provider independently demonstrates this live read. Only compare option IDs and names from a demonstrably complete, fully paginated GraphQL set. Empty, omitted or truncated GraphQL options (including unresolved hasNextPage) are non-authoritative. They cannot indicate absence, veto approval of valid REST choices or stand for a null item value. Hold on unavailable, empty or inconsistent REST definitions or disagreement with a complete nonempty GraphQL option set. Fetch item values separately with explicit field IDs. Distinguish an explicit null from an omitted field.

Normative REST wire sample. Captured directly on 2026-12-18 UTC using gh api users/kburson/projectsV2/24/fields without a query or field transformation. Below is the entire Disposition object as returned, retaining its array wrapper and omitting unrelated fields. The nested name.raw is present on the wire.

```json
[
  {
    "id": 444515137,
    "name": "Disposition",
    "data_type": "single_select",
    "created_at": "2026-11-15T12:33:29Z",
    "updated_at": "2026-11-15T12:33:29Z",
    "node_id": "PVTSSF_lAHOABCEY84Bq1hZzhp-w0E",
    "project_url": "https://api.github.com/users/kburson/projectsV2/24",
    "issue_field_id": 49931193,
    "options": [
      {
        "id": "87423120",
        "name": {
          "raw": "BLOCKED",
          "html": "BLOCKED"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "RED"
      },
      {
        "id": "87423121",
        "name": {
          "raw": "Delivered",
          "html": "Delivered"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "GREEN"
      },
      {
        "id": "87423122",
        "name": {
          "raw": "Discarded",
          "html": "Discarded"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "GRAY"
      },
      {
        "id": "87423123",
        "name": {
          "raw": "Duplicate",
          "html": "Duplicate"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "YELLOW"
      },
      {
        "id": "87423124",
        "name": {
          "raw": "Replaced",
          "html": "Replaced"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "PURPLE"
      },
      {
        "id": "87423125",
        "name": {
          "raw": "Incorporated",
          "html": "Incorporated"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "BLUE"
      },
      {
        "id": "87423126",
        "name": {
          "raw": "Deferred",
          "html": "Deferred"
        },
        "description": {
          "raw": "",
          "html": ""
        },
        "color": "PINK"
      }
    ]
  }
]
```

list_project_fields concatenates page arrays in order without rewriting objects. The parser preserves numeric id and issue_field_id, string node_id and string option IDs. Flatten REST options[].name.raw to a canonical string and ignore html, description, color and timestamps. Complete valid REST alone verifies schema without a GraphQL fetch. If comparing complete GraphQL options, match field id to REST node_id, dataType to single_select case-insensitively, scalar option name to the canonical string and option id to its REST string. Never treat a scalar GraphQL name as the REST wire shape. Separate mapping approval still applies.

| Existing choice | Observed option ID | Allowed meaning |
| --- | --- | --- |
| BLOCKED | 87423120 | Active impediment, never terminal proof |
| Delivered | 87423121 | Verified delivered outcome |
| Discarded | 87423122 | Authorized abandonment |
| Duplicate | 87423123 | Authorized duplicate with reference |
| Replaced | 87423124 | Authorized supersession with successor |
| Incorporated | 87423125 | Explicit absorption with destination and supported resolution |
| Deferred | 87423126 | Postponement, no implicit completion |

These are proposed mappings. Require approved unique mappings before use. Hold unsupported resolutions, including unverified delivery, instead of coercing a label. Never create or clear options automatically.

Run #1237 in packaged order after mandatory terminal validation.

| Checks | Required evidence |
| --- | --- |
| 1 merged revision, 2 linked PR | Accepted delivery ledger against merged repo, target and commit or tree. Verify issue and Project relationships separately. Use non-closing native links. At a documented cap prove the entire ledger via exact child attribution. No child writes. |
| 3 size, 4 estimate | Accepted revision, allowed size, positive amount with units, basis and scope. Keep superseded revisions. |
| 5 Actual, 6 coverage | Clip eligible UTC intervals to the subject’s own cycle and frozen proof endpoint, union overlaps and subtract pauses. Convert the resulting duration once to hours and round once to four decimal places, half-even. The #1199 seconds reconstruction is only a historical non-native witness. Use the epic’s own window ending at aggregate qualification. Child intervals stay with their children. Never sum child hours or mix in allocated effort. Approved reconstruction is Partial and excluded from training. |
| 7 disposition | Match the authorized outcome to the verified field and option. |
| 8 Agent Cost, 9 Cost | Author the issue table before close. Match scoped unique receipts, actor, cached/new input, output, rate source, cutoff and conserved shares. Use only the selected price series, currency and precision. An authorized unknown requires reason, exclusion and verified blank amount. |
| 10 blocked | Preserve declared edges and unrelated external impediments. Compute active subject and dependent sets under the proposed outcome, including empty sets. Restore on reopen before readback. No duplicate queued effects. |
| 11 retrospective, 12 signoff | Dated current-cycle outcome, evidence, gaps and lessons. Independently authenticate the bound affirmative signer and revision. |
| 13 child housekeeping, 14 readback | Verify each required descendant’s effective proof and current values without mutation. Bypass caches and confirm every updated target plus the configured comparison scope. Retain receipts. |

Use native linkage without closing keywords. Verify merged delivery or the preterminal epic aggregate first. Stage the retro and signing request. Apply and verify closure, status, disposition and blocker deltas inside the guarded pre-seal sequence. Seal proof, commit the single existing terminal batch on the exact parent, publish and acknowledge. Post-publication sync is read-only audit. Any correction requires separate operator reconciliation. No prerequisite may consume the future Done event. A premature GitHub close enters reconciliation. A published operation with pending acknowledgement resumes by ID. Never send again on replay. Preserve original guards, aggregate request reconstruction, recovery restrictions and prior-cycle proof.

## External changes belong to the operator

Observe GitHub UI, CLI, automation and other integrations the same way. Compare the last confirmed common baseline, current native evidence and complete live observations at explicit audit, before any overlapping mutation, before completion and after publication. Recheck on the next synchronization after external edits. No continuous monitoring promise. Check issue state, project membership, status, priority, rank, size, estimate, actual, coverage, cost, disposition, PR links, blockers and scoped body evidence. Respect field ownership. A missing baseline needs explicit initial comparison and confirmation. Distinguish native-only change, expected pending operation, external divergence, two-sided conflict, agreement and unavailable evidence. Treat unexplained agreement as unverified until validated. Do not attribute an actor without evidence.

Before activation inventory every competing writer. Shipping the new code leaves the current --apply behavior in place. Until the authorized #1249 handoff, allow preview and Defer only for managed targets. Restore and Adopt require verified handoff and a released scope even for an operator. In particular the existing Sync Blocked-By workflow responds to close, reopen and planning changes. Drain active runs and switch it to observation-only for managed targets before assigning ownership to Core. Keep unmanaged targets isolated. A legacy job or queued retry must never race the coordinator or erase the discrepancy.

Classify fields before offering choices. Only priority and sibling-local rank may be adopted directly, after type, policy, sibling uniqueness and authority validation. Either may also be restored. Size and estimate require a new supported sizing revision. Actual, coverage, Cost, Disposition, Agent Cost, retrospective, signoff, merged revision, native links, issue state and board status require correction at their source or a separately authorized native operation. Never adopt these as proof. Restore projections only from verified sources where the field is writable and supported. No automated body rewrite. Reconcile blocker declarations through a separately authorized graph change with cycle checks, then restore only the managed projection. Preserve external impediments. Membership and identity conflicts require separate administrative repair. Unknown fields are observation-only. Defer is always available.

Warn with issue, field, previous value, planning value, GitHub value, observation time, source and affected dependents. Always offer **Defer**. Enable **Restore GitHub from planning** only for supported writable projections from verified sources, and **Update planning from GitHub** only for validated priority or sibling rank. Apply handoff, authority and freeze restrictions first. Explain unavailable choices and name the required repair without executing it. No automatic selection. In unattended mode retain a visible pending warning. Hold mandatory or overlapping changes until resolved. Unrelated work may continue. Show a preview and require an authorized, scoped choice tied to the exact observations. Refresh both sides before applying. Re-prompt after any change.

While the freeze is active only Defer is available. Retain pending warnings outside frozen refs. Neither business side may change. An independently authorized post-handoff repair outside the activation window requires an explicit operator release of the freeze for that named decision alone, refreshed comparison, expected tip, compare-and-swap and verified readback. Invalidate affected approvals, re-freeze and regenerate the adoption proposal. Unattended operation never takes this exception.

Restore only with qualified conditional mutation or safe atomic set semantics. Otherwise provide precise manual repair and verify afterward. Adoption uses a validated native revision or relationship operation with current authority and compare-and-swap. Never copy a board value over signed evidence, invent estimates, accept a cycle, trust a changed cost or force a state transition. Derived or protected fields require correction of the source and recomputation. Explain unavailable choices. Defer leaves business values untouched. Retain the decision and readback or pending reason separately. A second audit must be clean or show the remaining conflict.

## Release condition

Prove every guard using the installed candidate, including negative cases, on a controlled resource before approved live changes. Use a non-circular pilot with a real leaf and a parent with qualified children. Use explicitly approved pilot issues outside #1243–#1249. All seven bootstrap issues close manually, even after the switch. Preserve their records and reserve an audited, migration-compatible closeout path before the freeze. Verify actual native signoff, publication, audit, reversal and rollback. A failed test, unavailable mandatory capability, unresolved critical drift or missing production authorization holds activation and the next wave. Close the bootstrap epic by its recorded route without fabricating a native history for it.
