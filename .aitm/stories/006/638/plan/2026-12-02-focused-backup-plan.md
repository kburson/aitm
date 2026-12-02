# #638 behavior-focused backup unit coverage

**Base:** c8b149af13129fd64a323fe0207e035627602fb2. Ten existing backup and restore unit nodes are frozen. They pass and cover 171/363 lines and 43/116 branch exits. Earlier Usage-wide results are historical. Acceptance is at least 327/363 lines and 105/116 branch exits with only backup unit tests and coverage scoped to backup.py.

Keep all production code and existing test classifications. Put separate fixtures and test modules around publication and file copying, backup authenticity and staging, and retained-queue and restore policy. Share immutable byte fixtures and typed observations once within a module. Allocate fresh mutable stores and spies per test. Use real production parsing, comparison, and orchestration. Stub SQLite connections and snapshots, native publication and swap, and non-ephemeral IO. Private temporary files are permitted as inputs to an individual file operation. No live service, actual database swap, unrelated tests, or coverage exclusions.

## Behavior and deliberate failure cases

| Production mistake the case should catch | Observable contract |
| --- | --- |
| Aliased destination or parent replaced between validation and open | Refuse publication, close the descriptor, and preserve the destination. |
| Copy accepts public or changed source, leaks descriptors, or reports wrong digest | Fake metadata changes after read, record exact output and digest, and confirm descriptor closure on refusal. |
| Backup publishes wrong key or different sequence than the pinned reader | Both fail before publishing; no exported manifest or destination is committed. |
| Backup publishes if staging, destination parent or committed destination identity changes | Active check failures stop the relevant public operation; record no replacement of competing contents and no success receipt. |
| Candidate skips integrity/foreign-key checks or accepts busy checkpoint/changed identity | No validated candidate returned; verify expected SQLite requests with a fake connection. |
| Bundle accepts altered snapshot, manifest, unexpected top-level/store entry or missing anchor evidence | Public verification refuses before authority is staged; valid bytes yield an independently authenticated exact receipt. |
| Authority staging silently overwrites registration or anchor files | Existing contents stay or the operation refuses; valid anchor/manifests preserve exact bytes. |
| Retained queue accepts unsafe publications, invalid or ahead acknowledgments, conflicting command, or changed replay view | Refusal before swap; exact historical pending/final receipt accepted only with suitable command and digest. |
| Replay accepts missing anchor/configuration or session authority | Synthetic observations make the real backup policy refuse independently for each case. |
| Restore accepts mismatched schema/identity, loses authority or stopped state before swap, or silently accepts native swap failure | Assert preserved material and guard order before the fake swap. On valid restore require exact receipt. |

## Execution

1. Independently assess this exact plan before editing tests.
2. Add dedicated test modules for publication/descriptor IO, bundle/candidate/authenticity, and queue/restore. Make fakes fail loudly on unused host paths. Test meaningful refusals and success, assert exact bytes or state before relying on collaborator calls.
3. Combine only the frozen nodes and new backup unit modules. Record the exact after IDs and coverage arcs. Add portable fast-unit rows without edits to historical rows. Run Ruff and replay a handful of single production decision removals in scratch copies.
4. Refresh the stable browser report and document both metrics plus any residual meaningful gaps. Begin the next story only after this file reaches its floor.
