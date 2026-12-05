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
