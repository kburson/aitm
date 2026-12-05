# #1042 same-chat restart evidence

**Observed scope** Fresh capture-helper processes and fresh standalone app-server readers. The Desktop host itself was not restarted during these experiments.

## Actual retained Desktop readback

Two standalone app-server processes were launched sequentially using the installed bundled runtime. A read-only `thread/read` queried the exact existing disposable Desktop thread and the same completed composer turn in both processes. Both returned the same thread and completed turn with the same item count. No turn request was submitted and the running Desktop host services were untouched.

In a separate control, a consistent SQLite backup of the private live test store was reopened by fresh processes. The control selected #1042 in the private copy, then recovered the exact genuine forwarded Desktop turn already enrolled for #468. Recovery took 0.10 s and preserved the exact receipt bytes under #468. The new story exported zero receipts. The original store, protected planning ref and target chat were unchanged by this readback.

## Actual SQLite, stock adapter and synthetic crash boundaries

The hard-kill test used stock trunk `571cdea564531944003381e51b64573d1c5da4b8`, a disposable store and synthetic native rows. It killed the capture process at two boundaries and inspected or retried from fresh processes.

| Killed at | What persisted | Fresh helper result |
| --- | --- | --- |
| After `UserPromptSubmit` committed enrollment, before any terminal pointer | Exact enrollment under #1038. The supplied prompt path was not retained as a terminal callback. No native binding or receipt. | After a switch to #468, pathless Stop returned 3. Exact retry returned 2 with no retained terminal callback even after terminal bytes flushed. A newly supplied exact Stop path recovered the original #1038 turn. |
| After the terminal callback transaction committed, before first transcript read | Enrollment and exact callback. No native binding or receipt. | After a switch to #468, fresh exact retry returned 3 before terminal flush and 0 afterward. One complete revision-1 receipt under #1038 and zero under #468. |

[Sanitized crash-control results](restart-fixture-control.json). The stock status command reported `pending-binding` in both crash states. The coverage classifier changed to `pending-evidence` after callback persistence. Exact retry and terminal callback replay preserved frozen bytes. The local fixture writer published one byte-verified receipt. A second publication returned the same local bare Git tip.

The missing-pointer boundary is independent of rollout flush. Automatic same-chat recovery after a real Desktop restart, including whether the trusted `SessionStart` resume hook fires and how it discovers a missing pointer, remains open.

## Full Desktop restart with an exact pending attempt

The owner quit Desktop, reopened it, and opened the same disposable chat without a prompt there. This run used Desktop 26.1201.41126 and bundled CLI 0.174.0-alpha.17 on macOS 26.6.2. The observed original GUI process exited and the detached probe saw a period with no Desktop process. It accepted a successful exact `thread/resume` record only from the new GUI launch. Separate Desktop readback showed the original completed composer turn still latest and the owning chat idle. No trusted lifecycle callback trace appeared after restart.

Before the restart, an isolated private store had zero receipts, one pending attempt bound to #468, and an exact protected-local pointer to the already completed composer turn. The control had switched its current selection to #1042. This pending intent was prepared retrospectively for the restart test. It is not evidence of automatic production enrollment at the original composer start.

The detached probe survived Desktop shutdown. It observed the exact same-chat resume in 584.4 ms, reopened the pending intent, and used the shipped adapter to recover the final turn under #468. Authenticated Desktop readback and the scoped retained guard found no later prompt. The local fixture writer verified one exact mode `100644` receipt 2.295 s after resume. Replaying the identical frozen batch returned the same fixture tip. The receipt SHA-256 was `5aee79a5f4b19001130dade19f89132112d79b4212544f9c645937c72bfa2ca6`. No protected receipt was written by the restart probe.

A separate read-only `thread/read` against the bundled app-server resolved the exact native file and working directory from the known chat ID without a prompt or whole-workspace session discovery. The GUI resume record used to trigger this test is diagnostic evidence for the pinned Mac build, with no cross-version guarantee.

This qualifies the bounded external recovery control after an actual Desktop restart when the private exact target is already durable. It does not qualify recovery of a lost target, a fresh composer rollout under the latest owner header, or native `SessionStart` delivery.
