# #614 dual-baseline assertion inventory before edits

Trunk is `9ea3f1268e0ae09619be1bba5104fcd72cab99a7`. It contains C19 delivery `4fdf3b1f` and C32 delivery `0980f174`. The held #605 synthetic is `21ac4fb38662bfb86995073e91b0b7d8c6f306fa` (tree `9930066497ca5440ecee371da446689fe67f0fb5`).

The four baseline files are integration `test_c19.py` and `test_c32.py`, and unit `test_c19_paths.py` and `test_c32.py`. Only the C32 integration helper region differs. #605 adds forwarding for `participant_args` and `delivery_target`, syncs the planning fixture before updates, and appends to the fresh post-bind event log. The assertions and inputs of the original C32/C19 tests match across both sources. Product source additions on #605 change the story history created by bind and the preflight environment. C32 executor and C19 draft logic have identical source across both snapshots. The full Linux test runs will compare observable results and quantify timing separately.

| Existing case and assertions, both baselines | Expected proof after refactor |
| --- | --- |
| C32 `test_admit_stop_orders` fresh shared authority, exact worktree revision/tree, prepared then admitted, replay at the untouched planning tip | Real worktree, shared planning ref and retained admission replay |
| C32 first effective result and refused duplicate with one recorded launch | One real spent-admission replay plus typed dispatch and call count |
| C32 cancellation before launch, prevented and zero subsequent launches | Typed service cancel and dispatch |
| C32 result channel loss, uncertain, redispatch refusal, diagnostic finish retained and ineffective | Typed dispatch then observe_result, including exact ordered facts and launch count |
| C32 actual workspace lock during launch, pending cancellation, late pass ineffective | Real Workspace lock with two threads and event barriers |
| C32 superseded candidate proves stale source and untouched authority ref | Real advance of the source branch |
| C32 shared CAS loser with staged admission proved, verified remote trip closes clock, existing admission cancelled, retained activity provenance, no new launch, unchanged authoritative tip through offline and reconnected attempts | Real competing clones and actual push, stop publication and continuity; exception injection at ordering boundary only |
| C32 local-only published exemption and effective result | Real local planning store |
| C32 unconfigured capture refuses, configured capture admits, changed capture refuses at launch | Typed admission and dispatch with real capture predicate logic |
| C32 local-only running source moved, failed result retained and trip cause still time-limit | Keep real branch change and local stop. This combines a failed result, stale source, and local precedence absent from the shared late pass. |
| C19 installed idea add and list, original draft-discard route | Keep thin installed witnesses with the atomic discard and cross-clone replay |
| C19 local CAS loss prevents write, rebuilding uses fresh operation ID and verifies publication | Actual competing ref update and readback |
| C19 duplicate and retired suffixes, ambiguous and missing slugs, identity and stale document path | Actual path and intake logic with typed prepared blobs |
| C19 discard in one commit removes both paths, retains pre-discard tree and attachment hash; exact identity receipt in another clone, no extra commit | Real Git + remote readback; preserve prior tree, exact source hashes, and event lineage |
| C19 retry by operation, stale path, changed reason, graduated refusal and historical retry takes precedence | Actual intake over typed event/receipt/read inputs with unchanged write boundary |
| C19 independent advances on create and discard, discard retains exactly the same source tree and competitor content | Keep real discard and normal shared create, with typed create and discard applicability where generic shared replay is already covered by C09 |
| C19 related attachment race and two-clone tombstone collision | Keep real shared push for both, verify preserved source plus attachment, authoritative winner, retained recovery, and new ID after rebuild |

## #605 helper consumers to exercise

| Consumer | Imported boundary | Relevant #605 contract |
| --- | --- | --- |
| C33 | installed_attempt | Installed bind and active attempt used before applying capture contracts |
| C34 | installed_attempt | Active attempt with exact protected capture outputs |
| C35 | installed_attempt | Active attempt and actual managed verification command |
| C36 | installed_attempt | Installed binding supplies activity provenance |
| C37 | installed_attempt | Attempt clock and verified authority drive outcome/stop checks |
| C38 | installed_attempt, overrun_activity | Retain forwarding of configured participants and exact qualified activity provenance |
| C39 | bind_attempt | Direct bind with caller-owned planning advance and durable implementing history |
| C41 | bind_attempt | Direct bind with caller-owned planning advance and delivery-target history |
| C42 | bind_attempt | Direct bind with caller-owned planning advance and delivery evidence |
| C608 | installed_attempt | Participant arguments and preserved post-bind story event log, recovery and typed implementation rebind |
| C95 | installed_attempt | Actual installed managed verification and platform gate with active attempt |

The original helper signatures and bodies on trunk remain intact. Their #605-specific refinements stay intact in the prospective merge. The full before and after identity reassignment will be recorded against the individual collected test IDs. Hosted cancellation attribution to C32 or C19 remains unknown.
