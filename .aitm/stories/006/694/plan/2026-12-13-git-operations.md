# Git operations and adapter test budgets

December 13, 2026 · [Trunk source](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b) · [Release policy](../../../../ideas/2026-12/20261213-1657-release-git.md)

## Decision proposed

Budget each named adapter scenario by its expected direct Git calls. Document the command sequence, inputs, purpose, bounds and expected result. Use 15 as an inclusive review trigger for a new fixed scenario if a common number is useful. A change from five to six calls warrants explanation even below 15. For variable work, assert the formula at several input sizes. Reserve 20 for a demonstrated case. Neither number is a universal ceiling.

Count one invocation of Git by AITM as one operation. Count a batch once and record its item count. Record retries per attempt and for the whole operation. Attribute fixture setup, a test driver's own calls, Git helpers, OS launchers and nested AITM hooks separately. A child AITM process can issue its own direct calls. Capture those at its adapter boundary. Track process counts, bytes and elapsed time separately to catch real costs.

The existing rule is **fewer than 10 process starts per witness**, including descendants. The [approved roster](../retro/delivery.md) used 66 Linux, 25 macOS and 9 Windows starts. Raising the individual ceiling to 15 or 20 would admit all rows in the [older expanded roster](hosted-darwin-matched-matrix.md), yet its total would still be 161 against 100. The historical 100 is tied to that particular selection of hosts, fixtures and Git versions. Rebaseline any new release roster before enforcing a total. Preserve zero Git for isolated workflow tests. This analysis proposes no change to live gates.

## What the current tests actually launch

On macOS I used a temporary Python audit hook on subprocess.Popen in each pytest parent, recording Git argv by test. The two Core remote pairs share fixtures. Counts below include parent setup inside the scenario. They exclude children launched by Git and calls in separate Python interpreters. I ran the four Core integration modules listed below, the two Usage nodes, the TIA adapter module, the trusted CI node and the dashboard adapter module. All 15 tests passed including two additional TIA cases. The last column is historical OS-level evidence from the expanded roster, on a different revision. It illustrates the cost of measuring different things.

| Witness and purpose | Direct commands in order, with repeated calls grouped | Parent launches | Historical Linux / macOS starts |
| --- | --- | ---: | ---: |
| G01 pinned object lookup | check-ref-format, rev-parse discovery, symbolic-ref, rev-parse commit, rev-parse tree, cat-file --batch | 6 | 6 / 6 |
| G02 linked worktree and atomic refs | check-ref-format, rev-parse discovery, worktree list, update-ref --stdin twice | 5 | 5 / 5 |
| G03 observe and fetch privately | check-ref-format, rev-parse, remote get-url, ls-remote, fetch, for-each-ref | 6 | 9 / 9 |
| G04 patch acceptance and refusal | apply twice with patch bytes on stdin | 2 | 2 / 2 |
| G05 pinned Usage inputs | rev-parse, ls-tree file, cat-file blob, ls-tree missing path, ls-tree link | 5 | 5 / 10 |
| G06 leased Usage publication | config for route settings, push with lease | 2 | 7 / 9 |
| G07 test impact analysis | --version, rev-parse format and root, cat-file --batch twice for commit and tree, cat-file --batch-check, cat-file --batch for content, diff-tree | 7 | 7 / 14 |
| G08 dashboard | config names, rev-parse objects directory, ls-tree, cat-file blob, rev-parse checkout type | 5 | 5 / 5 |
| G09 trusted CI | rev-parse HEAD and tree separately, ls-tree, cat-file blob, rev-parse root, ls-files | 6 | 6 / 12 |
| G11 Core publication and stale readback | push twice, upload-pack for local winner readback | 3 | 9 / 9 |
| R02 hook chain | test driver invokes push --dry-run. Trace2 also reports receive-pack and hook-side check-ref-format plus two rev-parse calls | 1 driver | 5 / 5 |

Test locations under [Core integration](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/tests/integration) are test_c08_git_adapter.py, test_git_remote_adapter.py, test_c24.py and test_c12.py. Usage tests are test_native_pinned_git_reads_exact_bytes and test_native_receipt_git_leased_file_push. Tooling uses test_tia_git_adapter.py, test_trusted_git_reads_exact_bytes_and_ignores_ambient_runtime and NativeDashboardGitTests. The original [witness roster](witness-roster.md) documents older fixtures. Windows NTFS is a separate installed-product test.

## Why a global ceiling fails

I called Repository.create_commit on a disposable repository using the shell Git 2.42.1, with a prepared empty parent and distinct regular files. I counted only the method call and independently read back every result. Repository construction, root setup, later ref publication and independent readback are outside this measurement.

| Files written | 1 | 5 | 9 | 10 | 14 | 15 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct calls measured | 7 | 11 | 15 | 16 | 20 | 21 | 26 |

The method loads the parent index once, writes one blob per non-deletion, batches index updates, writes the tree, checks changed paths, checks all resulting bytes in one batch and creates the commit. That is **6 + non-deleted writes** for a nonempty request. Deletions need no hash-object. Fixed-author migration substitutes a commit hash-object for commit-tree. The empty request skips batch readback. Ref compare-and-swap adds one separate update-ref. Usage receipt staging has **4 + files** from source inspection, before fetch, comparison, publication, reconciliation or cleanup. AITM can cross 20 with valid inputs. A budget per test could also be evaded by splitting a workflow into smaller tests.

## Command inventory

These are direct command families in the tracked Core, Usage, dashboard, board, CI and release paths at the cited revision. Each row assumes the standard git executable. Arguments illustrate material variants. The inventory excludes arbitrary user hooks, third-party actions, Git's internal child commands and commands used only to construct test fixtures. Setup prints add and commit instructions for users. AITM's programmatic commits use plumbing. GitHub API and gh calls are separate interfaces.

Sources include [Core store](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/src/aitm_core/store), [delivery trees](https://github.com/kburson/aitm/blob/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/src/aitm_core/delivery/trees.py), [Usage effort](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-usage/src/aitm_usage/effort), [tools](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b/tools) and [workflows](https://github.com/kburson/aitm/tree/1cd252acaace6263338be261bdeccf97d999923b/.github/workflows).

| Invocation | Why the caller needs it and what the adapter should verify |
| --- | --- |
| `--version` | Identify the runtime used for TIA and observation. Compare the actual runtime with the selected release version. |
| `--exec-path` | Discover helper directory for native process diagnostics. Keep this out of ordinary application selection. |
| `rev-parse` | Discover root, common directory, hooks, objects, object format and shallow state. Resolve exact commits, trees and paths. Preserve embedded newlines in directory names. |
| `config --null` | Inspect repository settings, origin and route rewrites. Distinguish absent settings from read failure. |
| `check-ref-format` | Validate literal branch, remote and temporary ref names before use. |
| `symbolic-ref -q` | Identify attached HEAD and reject indirect refs where direct ownership is required. |
| `show-ref --verify --hash` | Obtain an exact named ref without prefix matching. |
| `for-each-ref` | Enumerate scoped names and inspect a fetched candidate's name, kind and object ID. |
| `worktree list --porcelain -z` | Identify linked checkouts and ownership before ref changes. |
| `ls-files -z` | Read indexed, staged, flagged or untracked paths for capture, CI inventory and TIA. |
| `ls-tree -z` | Inspect names, kind, mode, size and OID at a pinned tree. Verify missing paths and links. |
| `cat-file` | Check existence, type and size. Read blobs, commits and batched objects with exact byte framing and missing results. |
| `show` | Read a pinned release file, commit subject, message, parents or identity without checkout. |
| `log` | Locate first-parent text changes, path origin and receipt predecessors. |
| `reflog show` | Recover recent local ref movements and operation messages. |
| `rev-list` | Walk parents, replay ranges, first-parent history and object availability. |
| `merge-base` | Test ancestry, common history and ambiguous bases. Separate a negative result from execution failure. |
| `diff-tree` | Compare pinned trees, preserve raw paths and validate the approved write set. |
| `diff-index --cached` | Compare the staged index to its base for local test selection. |
| `diff` | Read trusted raw changes and check checkout cleanliness in CI. |
| `status --porcelain` | Detect tracked modifications in observers, release checks and isolated test checkouts. |
| `init --bare --object-format` | Create a disposable delivery object store matching the source format. |
| `mktree` | Create an empty root tree for initial planning history. |
| `hash-object` | Write exact blob or deterministic commit bytes. Trusted CI also hashes a file without filters. |
| `read-tree` | Seed a private index from a pinned parent. |
| `update-index -z --index-info` | Apply additions, replacements and deletions in one byte-safe batch. |
| `write-tree` | Materialize the private index and return its exact tree. |
| `commit-tree` | Create a root or parented commit independently of the user's checkout. |
| `update-ref` | Create, retain, delete or compare-and-swap refs. Exercise atomic --stdin transactions and stale refusal. |
| `merge-tree --write-tree` | Calculate integration results in isolation and recognize conflicts. |
| `pack-objects --stdout --revs` | Export selected revision data from a source repository. |
| `index-pack --stdin` | Import the pack into a separate object store and verify object availability. |
| `apply --whitespace=nowarn -- -` | Apply review patch bytes in the chosen workspace and surface rejection. |
| `remote get-url` | Resolve fetch and push destinations, including multiple URLs and configured rewrites. |
| `ls-remote` | Read an exact remote ref or default symbolic HEAD without changing local state. |
| `fetch` | Bring a candidate into a private ref or refresh an explicit planning or CI ref. Test destination and side effects per caller. |
| `push --porcelain --force-with-lease` | Publish only against the expected remote value. Verify winning, stale and uncertain outcomes. |
| `upload-pack --stateless-rpc --strict` | Core directly requests a protocol-v2 ref advertisement for local file readback. Other transport helpers are descendants. |
| `archive` | Export pinned source bytes for trusted CI and release builds. |
| `clone` | Prepare the isolated category sweep checkout. |
| `checkout --detach` | Select the sweep's exact revision in that disposable checkout. |
| `fsck --full --no-dangling` | Check object integrity in the delivery pilot workflow. |

## Adapter integration coverage to require with a budget change

The 190 focused unit tests passed across test_git_adapter_contract.py, test_git_object_protocol.py, test_git_refs_contract.py and test_git_remote_file.py. They check exact arguments and error handling with fakes. The real tests above demonstrate selected paths. A passing G01–G11 roster alone cannot establish coverage of every command variant. Reuse existing native cases when they verify the same observable contract.

| Priority | Existing evidence | Additional acceptance checks for a budget revision |
| --- | --- | --- |
| 1. Core writes | G01 reads, G02 transactions and the disposable write experiment | Add one parameterized Repository.create_commit integration case with one, nine, ten and fifteen files, a mixed deletion and a deletion-only request. Observe GitRuntime calls, verify 6 + writes for nonempty requests, bytes, parent, mode, deletion and untouched user index. Count publication separately and prove stale publication leaves the winner intact. |
| 2. Usage receipts | G06 checks the leased push | Verify 4 + files during staging, route choice, private fetch cleanup, no-op retry and persisted bytes. Track failed and retried pushes independently. |
| 3. Pinned and staged reads | G01, G05, G07, G08 and G09 | Extend existing fixtures where needed for staged and untracked paths, missing versus malformed objects, multiple batch requests and exact modes. Assert one batched read for many Core blobs. |
| 4. History and integration | G02, G03, G11 and broader shared-store tests | Map exact variants for ancestry, shallow history, conflicting merge-tree, pack export/import and reflog recovery. Test only gaps against a disposable repository and verify resulting IDs, bytes and ref values. |
| 5. CI commands | Existing checkout, pilot and release jobs | Confirm the selected release Git actually runs in each executing environment. In particular core_release.py uses /usr/bin/git. A PATH change alone cannot select its executable. Validate archive content, revision and clean checkout in their owning jobs. |

Use the standard Git entry point on every supported platform. Select the latest stable version once per release candidate and verify the effective version in each job. Keep arguments, stdin, environment, expected exits and parsing checks in isolated unit tests. Use integration tests for behavior that requires Git. Update the category inventory and verify the 8% cap when adding native cases. Preserve separate process diagnostics to investigate performance changes. Maintain a command ledger per scenario so an unexpected call fails even when its total stays below the review trigger.

The three Apple launcher proposals [#874](https://github.com/kburson/aitm/issues/874), [#875](https://github.com/kburson/aitm/issues/875) and [#876](https://github.com/kburson/aitm/issues/876) were closed as Not Planned. Existing tests continue to exercise the standard interface.

## Default Git API for future repair work

Treat the inventory as a record of current usage. Future AITM repair code needs a general way to invoke the release-qualified Git CLI, including commands absent from this inventory. Core already implements that primitive in [GitRuntime.run_in_repository](https://github.com/kburson/aitm/blob/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/src/aitm_core/store/objects.py#L109). Adopt its calling convention as the default internal interface. Inject the runtime into repair services so tests can substitute a recording fake.

```python
result = runtime.run_in_repository(
    root, "--literal-pathspecs", "log", "-n", "20", "--format=%H", revision, "--", path
)
```

Pass a validated revision and a literal path argument. Git receives separate arguments and the repository root through -C. The runtime accepts optional stdin bytes, an alternate index and a protocol selection. It returns the exit code and raw stdout and stderr. The caller interprets expected outcomes for that command and handles launch errors separately. The runtime profile chooses the executable and environment. Keep a common invocation contract across hosts.

Prefer existing domain methods for routine operations such as exact ref observation, private fetch and leased publication. Route agent requests through the authorization boundary below before using the general method. Add a named operation when multiple callers need the same semantics or a repair requires state management. Keep command construction within trusted adapter or repair code. A user-facing repair action should accept structured inputs for its purpose.

| Need | Existing support or future behavior to qualify |
| --- | --- |
| History and diagnosis | Core uses log, show, rev-list and reflog. Use bounded output and test literal paths and empty results. |
| Fetch and push | Reuse GitRemoteAdapter for private refs, expected remote values, stale leases and reconciliation after an uncertain result. |
| Cherry-pick | Apply selected commits in order. Test clean, empty and conflicting picks, continuation and abort. |
| Merge | Existing merge-tree calculates a result without updating a checkout. A working-tree merge also needs explicit fast-forward policy, conflict handling and verification of resulting parents. |
| Pull | Specify the remote, branch and integration policy. Prefer fetch followed by an explicit integration step when recovery needs a checkpoint. Qualify pull --ff-only for a direct fast-forward operation. |
| Rebase | Pin the starting tip, upstream and destination. Exercise clean replay, conflict, continue and abort. Verify rewritten history before publication. |

For checkout-changing repairs, record the starting branch, tip and working state, use an isolated repair worktree where feasible, and recognize any operation already in progress. After an interruption, inspect Git state before retrying. Verify the intended result or restoration of the starting state on abort. A conflict can leave a resumable operation. A failed process alone cannot establish rollback.

When adopting a repair as a standard toolkit operation, document the command, purpose, expected calls per attempt and side effects. Field use can precede that work. Unit-test argv and response handling with a fake. Exercise real Git against disposable repositories for new external behavior, including failure and recovery. Count direct invocations and separately capture work performed by compound commands such as pull. These are design requirements for future repairs. The existing runtime can launch the commands today. End-to-end repair support requires the corresponding behavior tests.

## Field repairs in a working project

**Requirement.** A running agent must be able to request any locally available Git operation, including one unknown when AITM shipped. An authorized repair must be possible on the installed version in the active session without vendor intervention, package publication or agent restart. An unrecognized invocation requires live user approval even when it appears read-only. Command counts never grant permission.

**Proposed authority model.** The runtime knows how to launch Git. A separate policy decision determines which effects the agent can cause. The project owner defines standing repair permissions and who can authorize exceptions locally. The requesting agent supplies a reason and evidence. It cannot grant itself an exception by writing a convincing explanation.

| Request | Decision |
| --- | --- |
| Ordinary workflow action | Apply the configured state, ownership and evidence requirements to the proposed effect, regardless of which command produces it. |
| Recognized local diagnosis within existing permission | Run immediately when the effective operation is read-only and stays within authorized data access. |
| Recognized local repair covered by standing policy | Validate evidence and scope, then execute under that policy. No per-command owner interaction is required. |
| Unrecognized invocation or any authorized-only command | Require live user approval of the exact invocation, including a trial in a disposable copy. Record the approval against the story before execution. |
| A command whose effects overlap a protected workflow operation | Apply the same workflow prerequisites regardless of command spelling. Record any hold against the approval. |
| Workflow transition, approval, publication or change to enforcement authority | Require the applicable workflow decision. A repair grant cannot manufacture evidence, grant ownership, weaken its own rules or confer remote publication rights. |

### Validating purpose

1. Capture the observed failure, affected project and worktree, current story and holder when available, relevant refs and local changes, and the intended outcome. Verify the symptom against local observations. A broken planning store may require an independently configured project authority.
2. Bind the request to the proposed Git arguments, inputs, intended writes, permitted resources, recovery point and measurable success condition. Include effects on shared Git metadata, other worktrees, hooks and nested programs. Prefer an isolated trial if effects cannot be determined. A linked worktree shares repository state.
3. For authorized-only commands, obtain independent live approval for each invocation. Reject replay, drift or expansion. A resumed repair requires fresh approval for each new authorized-only invocation.
4. Preserve uncommitted, staged and untracked work before mutation. Coordinate writers, recheck the expected state, and record intent outside the affected writable state. When an interruption occurs, inspect the actual result before repeating any step.
5. Compare resulting changes with approved scope and success criteria. Revalidate the planning history, worktree binding and relevant workflow guards. Invalidate evidence tied to a changed candidate. Resume at the last valid workflow state. If verification fails, retain the recovery point and reconcile without overwriting concurrent work.
6. Record the redacted request, evidence, authority, observed changes and outcome. Keep this record locally available when the package registry or planning store is unavailable.

### Story evidence for authorized-only Git commands

Every command receiving live user authorization follows this protocol. Core must be able to answer who approved what, why, which command actually ran, and what happened. Include approvals that expire, are revoked, fail a guard or never reach execution.

1. **Bind the story.** Resolve the project, repository, worktree, story ID, active attempt, agent and relevant starting state before requesting approval. Require an explicit story association if the active story is ambiguous. Show the user the exact Git invocation, scope, purpose and expected effects through a trusted interface.
2. **Record approval immediately.** On live confirmation, durably append a story-linked approval receipt before issuing a single-use grant. Include a unique request ID, verified user identity, approval time, expiry, challenge ID, policy revision and the approved request digest. Retain the canonical request and a verifiable attestation from the trusted approval channel binding the user's decision to that digest. An agent-provided transcript or a digest alone cannot prove consent.
3. **Verify at execution.** Core checks the attestation, story binding, current state, expiry and applicable workflow guards. Bind the digest to the selected executable, ordered argument vector, working directory, effective options, relevant environment and stdin digest. Compare the actual launch request with the approved request. Consume the grant atomically with recording dispatch intent. A mismatch or unmet guard produces a recorded refusal.
4. **Record execution separately.** The trusted executor records the actual command digest, start time and launch evidence, then exit status or interruption, completion time, verified effects and resulting state. Link each receipt to the approval ID and digest. Distinguish failure to launch from an executed command that failed. After a crash, preserve an uncertain outcome until reconciled. Never infer execution from approval or retry automatically.
5. **Expose the audit trail.** Append references and receipt digests to the story's events.jsonl and retain immutable evidence under attachments/git-authorizations/<request-id>/. Show an Authorized-only Git commands history with time, command, purpose, approving user, execution status and links to both proofs. Count confirmed launches once, including failed exits. Show unresolved attempts separately.

The trusted local journal is the durable source for these receipts. If the planning store is damaged, queue evidence under the same project and story identity and reconcile it exactly once when restored. If durable recording is unavailable, hold execution. Keep signing authority, reusable credentials and live grants out of story files. Protect sensitive request details in restricted storage and publish only redacted views with verifiable references. The story must remain auditable after grant expiry.

### Enforcement boundary

The current [hook guard](https://github.com/kburson/aitm/blob/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/src/aitm_core/setup/hooks.py#L185) checks planning commits and pushes. The [existing repair planner](https://github.com/kburson/aitm/blob/1cd252acaace6263338be261bdeccf97d999923b/packages/aitm-core/src/aitm_core/store/repair.py#L112) provides a precedent for checking an observed failure and exact starting tip. Neither provides general field authorization.

An agent with unrestricted shell and filesystem write access to the same protected state can act outside an adapter. Enforced mode therefore needs a trusted executor controlling protected writes across Git, shell, editor and other tool access. Keep policy, grants and authoritative evidence outside the agent's write authority. Where the host cannot provide this separation, describe the controls as advisory. Enforce remote publication rules at the remote boundary as well.

### Acceptance examples

- A previously uncatalogued Git command repairs a disposable copy offline. An authorized change reaches the active project in the same session. Exercise this with the installed package and no source edits.
- A mistaken or fabricated purpose, another agent's grant, a changed tip and a request that exceeds its approved scope each fail before protected mutation.
- A repair to a working branch preserves unrelated staged and untracked changes. Changed candidate evidence becomes stale. The agent still needs normal review and delivery gates.
- A damaged planning store can invoke local recovery under independent authority. An interrupted repair resumes or reconciles exactly once and retains its audit record.
- Check equivalent effects through multiple execution paths. Verify that protected writes require the same authority, including when the requested Git operation triggers other programs.
- Approve a command and leave it unused. The story shows the approval immediately and zero launches. Expiry preserves the proof.
- Verify a successful launch and a nonzero exit against their separate approvals. Reject modified arguments, a different story and concurrent reuse. Detect altered evidence.
- Approve a command equivalent to a guarded mutation while a prerequisite is missing. Show the approval and guard refusal with zero launches.
- Interrupt dispatch and restore a damaged planning store. Reconcile each receipt once, retain uncertainty where needed and verify the history after restart.
