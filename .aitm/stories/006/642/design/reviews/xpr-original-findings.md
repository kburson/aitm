# Standalone Cross-Provider Design Review: AITM #642 External Interface Adapters and Contract Tests

**Artifact SHA-256 (as supplied):** `5af27a4ba30fb89a2f8f4ae959c2ac7e5496d1e60420805548951c1170be4095`
**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a provider independent of the author
**Review type:** Standalone declared design review. It is not native protocol attestation and does not approve any code.
**Scope and limits:** I reviewed only the supplied text, without running tools. I did not recompute the hash, resolve the baseline SHA `1bdc156e…`, open the linked evidence, or check the 15/554 node counts or the #627 start counts. These findings apply to the text as it appears under the SHA above.

## Verdict: **REQUEST REVISIONS**

The overall direction is sound. The design has typed ports, a composition-root runtime choice, and real-runtime witnesses that stop at the adapter boundary. It keeps a clear line between GitHub fixture evidence and live evidence, enforces a shrinking-baseline cutover, and sets out a story format that matches the owner's constraints. However, five gaps would each let a plan that follows the design's letter break an owner constraint or produce a misleading qualification claim.

## Blocking findings

### 1. The exclusions for workflow shell, third-party actions and deployment infrastructure are unbounded, so the adapter boundary can be met vacuously

**Cited:**
- *Boundaries and ownership*, final paragraph ("Deployment infrastructure remains responsible for checkout, runner bootstrap and artifact transport…", "An AITM-owned endpoint request implemented in CI shell is still an adapter caller", "Preserve third-party actions' own platform behavior")
- *GitHub REST* row ("operational calls currently embedded in workflow YAML", "Keep existing operational dispatch targeted")
- *Cutover* 3 ("reviewed path/symbol allowlist for adapter implementations", "legacy baseline is empty")

**Defect:**
- No criterion separates "deployment infrastructure" from an "AITM-owned endpoint request". Artifact transport and checkout appear in the infrastructure exclusion, and they also appear as adapter scope (Git "CI source identity", REST "artifact read/write").
- "Is still an adapter caller" does not require the shell step to reach the external system through a typed adapter class.
- The allowlist is not limited to typed adapter implementations.
- Excluded calls do not have to be inventoried.

**Plan this permits:**
- Remaining `git`, `gh api` and `curl` YAML steps, or inline `github-script` calls, get reclassified as infrastructure.
- A bash helper gets allowlisted as "the GitHub adapter".
- The baseline is declared empty while external interactions still bypass typed adapter classes. This violates owner constraint 1.

**Required change:**
- State that every AITM-owned external operation in workflow YAML, scripts or inline action code reaches the external system only through a typed adapter class, invoked through a supported AITM entry point.
- Limit allowlist entries to typed adapter implementation modules/symbols, plus any generic executor those adapters use internally.
- Require every call excluded as infrastructure or as third-party action behavior to appear in the step-1 inventory with a reviewed rationale.
- Make the ownership check scan those files so that a new, uninventoried call fails.

How each job obtains the package that carries the adapter belongs to planning.

### 2. Runtime selection does not keep test doubles or silent degradation out of production

**Cited:**
- *Decision* (deterministic fake adapters)
- *Boundaries and ownership* ("The production composition root supplies concrete adapters and chooses the runtime")
- *Git CLI* row ("Select the executable/version and environment at composition")
- *Filesystem* row ("Select OS implementation by capabilities of the actual filesystem and host")
- *Runtime support* ("Do not weaken … to gain parity", "Unsupported optional capabilities produce an observable outcome")

**Defect:**
- The design says who composes adapters but not which inputs may switch the runtime. Nothing stops fakes, replay transports or fault injectors from being selected through environment variables or configuration on normal entry points.
- The no-weakening rule is scoped only to "parity". Capability-driven selection on Linux or macOS could therefore fall back to weaker locking, atomicity or confinement, reported only as an "observable outcome".
- Only the *Containment* row requires refusal when a capability is missing.

**Plan this permits:**
- An `AITM_ADAPTERS=fake` style switch that the installed CLI or a hosted job honors.
- A replay GitHub transport that a delivery gate could read as canned status.
- A filesystem adapter that picks non-atomic replace or advisory-only locking with a warning.

Each of these breaks the owner's requirement to preserve security and delivery gates.

**Required change:**
- Fakes, replay transports and fault injectors may be injected only by test composition. They must not be reachable through any production entry point's configuration or environment, and production composition fails closed if one is supplied.
- Runtime or implementation selection never substitutes an implementation with weaker confidentiality, locking, atomicity, confinement or containment guarantees.
- When a required guarantee is unavailable, the adapter returns an explicit unsupported or refusal outcome. This generalizes the Containment rule to all adapters.

Selection precedence and probing mechanics belong to planning.

### 3. The Git start budget cannot be enforced as written

**Cited:**
- *Decision* ¶2 ("fewer than 10 starts per endpoint", "at most 100 … per host", "reports … the aggregate across the required matrix", "Exceeding the applicable bound fails qualification")
- *Runtime support* (Git qualification matrix)
- *Cutover* 3 ("measurement blind spots and unsupported hosts reported explicitly")
- *Cutover* 5 ("keeping trunk usable after every merge")

**Defect:**
- **(a)** "Endpoint" is undefined. It could mean a test node, an adapter operation or a production implementation. The expanded Git witness list (CAS, worktrees, patch replay, bare-remote pin/fetch/lease, the hook test) can be counted in different ways.
- **(b)** The aggregate across the matrix is reported but has no bound, so "applicable bound" is undefined for repeated executions. The owner states the 100 limit suite-wide.
- **(c)** Blind spots on *required* hosts are reported rather than failing. #627 qualified both macOS and Linux with full accounting.
- **(d)** The design does not say whether the budget is a merge gate for each story or only a later qualification sweep. Stories merged independently could exceed the budget together between sweeps.

**Plan this permits:**
- A Git-version matrix whose combined cost is unbounded.
- Per-endpoint counts made to fit by regrouping tests.
- A required Linux or macOS lane with accounting gaps that still passes.

**Required change:**
- Define the endpoint unit in a way consistent with the #627 attribution (C08, C24, TIA).
- State the bound that applies to repeated or matrix executions: either an explicit aggregate ceiling approved by the owner, or an owner-acknowledged rule that the limits apply per execution.
- If measurement is unavailable on a required Linux or macOS job, qualification fails.
- Evaluate the budget on each story's candidate and on trunk after merge, so that a breach blocks further merges.

### 4. Fixture-only qualification can replace the required real-runtime proofs

**Cited:**
- The table column "Real contract proof to retain"
- *Cutover* 1 ("live witness or reason for fixture-only coverage", "documented redundant witness")
- *Cutover* 4 ("Qualify every adapter operation either by a named live witness … or by an explicit fixture-only qualification limit")
- *Runtime support* (GitHub fixture-only rules)

**Defect:**
- Step 4 offers the fixture-only alternative unconditionally. The only circumstances the design defines for using it are an unavailable live GitHub target and provider clients.
- Nothing makes the local real-runtime proofs in the table mandatory. These include CAS with a stale result, linked-worktree discovery, atomic replace, lock exclusion, SQLite WAL, containment denial and uv offline reuse.
- Nothing requires that retiring C08, C24 or TIA comes with a real-runtime successor.

**Plan this permits:**
- Git, filesystem, SQLite or containment operations get marked fixture-only.
- Their integration nodes are deleted against a fake-backed "redundant witness".
- Completion is still claimed. This defeats the purpose of the contract tests.

**Required change:**
- Each proof listed in the table is required acceptance for its interface's qualification.
- A fixture-only limit is permitted only for live GitHub (target unapproved or unavailable), live provider clients, and capabilities that are unsupported on a host under platform policy. Any other fixture-only disposition requires a design revision.
- When an assertion about interoperability or runtime semantics is replaced, its successor must also be a real-runtime test. Only assertions about AITM workflow behavior move to fakes.

### 5. Test reclassification is unconstrained relative to the unit-floor and integration-ratio gates

**Cited:**
- *Decision* ¶2 (the 15 + 554 inventory, "record a disposition")
- *Cutover* 1
- *Cutover* 4 ("Validate … unit floors, integration ratios", "Update the checked-in test category catalog and shard weights where classifications change")

**Defect:**
- The design moves most of roughly 569 integration nodes to fake-backed tests. That directly changes the quantities the floor and ratio gates measure.
- The design defines neither the set of dispositions nor the catalog category each one maps to.
- It does not state that the gate thresholds stay fixed, even though it explicitly permits catalog edits.

**Plan this permits:**
- Recategorizing nodes, or editing thresholds, so the gates stay green.
- Labeling real-runtime tests as unit tests, or the reverse.
- An intermediate merge that fails the ratio. Any of these breaks the owner's "preserve … unit floors and integration ratios".

**Required change:**
- Define the disposition set. For example:
  - retained real-runtime adapter contract
  - converted to a fake-backed workflow or component test
  - packaging smoke
  - removed as redundant, with a named witness
- Assign each disposition its catalog category according to what the test actually executes.
- State that floor and ratio thresholds do not change without separate owner approval, and that every story's merge satisfies them.
- If the intended conversion makes the current ratio impossible to satisfy, the design must say so now and route it to an owner decision rather than leaving it to a story.

## Non-blocking observations

- **Plan gate wording.** *Cutover* 5 says "Publish the plan only after…", but the owner constraint is that no plan is *generated* before acceptance. Align the wording.
- **Provider-client live qualification.** The *External CLI* row has no credential-isolation or separate-approval statement equivalent to the GitHub section. Consider stating that live client checks stay out of credentialless PR CI and need approval.
- **Git fixture hermeticity.** Real Git witnesses should isolate global and system config, hooks paths, `core.fsmonitor`, credential helpers and signing. These can spawn descendants charged to the budget or reach the user's environment. This is adequate as planning detail under "controlled fixtures", but worth naming.
- **Packaging smoke scope.** The *Decision* wording "prove the distribution is usable" is broader than the uv row, which covers startup and extension discovery/load. Tighten it so the smoke cannot execute workflow behavior against real runtimes.
- **Launch-service checks.** Real launchd/systemd registration should state cleanup and per-user isolation on developer hosts.
- **Inventory phrasing.** "The other category catalog labels 554 nodes" is ambiguous. Also, it is unclear whether "each current collected node" means the baseline or the implementing story's trunk. #631 reconciliation is already scoped to current trunk, and node dispositions should be scoped the same way.

## Traceability of owner constraints

| # | Owner constraint | Design location | Status |
|---|---|---|---|
| 1 | All external interactions through typed adapter classes | Decision; Boundaries; Cutover 3 | **Partial** (F1, F2) |
| 2 | External-runtime tests assert only the adapter interaction, not AITM workflow behavior | Decision; table; Cutover 2 | Met (packaging-smoke wording note) |
| 3 | Design reviewed and accepted before a plan is generated | Cutover 5 | Met in substance; wording says "publish" |
| 4 | Separate P2 stories assigned `kburson` | Cutover 5 | Met |
| 5 | Each story capped at 4 hours | Cutover 5 (waits tracked separately) | Met |
| 6 | Grouped under one label | Cutover 5 (`external-interface-contracts`, proposed) | Met |
| 7 | Each story is an ordinary independent PR directly to trunk | Cutover 2, 5 | Met; per-merge gate holding depends on F3, F5 |
| 8 | Zero workflow Git starts | Decision ¶2; Cutover 3 | Met in intent; enforcement depends on F3 |
| 9 | Fewer than 10 starts per live endpoint; at most 100 suite-wide incl. descendants and fixture phases | Decision ¶2; Runtime support; Cutover 3 | **Partial** (F3) |
| 10 | No automated tests creating GitHub issues or PRs | Runtime support | Met |
| 11 | Preserve security, delivery gates, unit floors, integration ratios | Runtime support; Cutover 4, 5 | **Partial** (F2, F5) |
| 12 | Linux/macOS native; Windows portable commands only | Runtime support | Met |
| 13 | C08, C24, TIA are the observed native Git endpoints | Decision ¶2; Git row | Met (retirement safeguard under F4) |
| 14 | Existing GitHub REST claims are replay plus some real offline attestation | GitHub REST row; External CLI row | Met |
| 15 | Live GitHub target needs separate approval and is currently unqualified | Runtime support | Met |

## Coverage of the requested focus areas

| Focus area | Result |
|---|---|
| Runtime switching | F2 |
| Call-site ownership across packages and workflow shell | F1. The rule on sharing across packages is otherwise adequate. |
| Credential and fixture isolation | Met for GitHub; notes on provider clients and Git hermeticity |
| Preservation of behavior | Met (Cutover 1, 2, 4), subject to F4 |
| Independently mergeable migration | Met, subject to per-merge gating in F3 and F5 |
| Classification of existing tests | F5 |
| Enforceable qualification | F3, F4 |
