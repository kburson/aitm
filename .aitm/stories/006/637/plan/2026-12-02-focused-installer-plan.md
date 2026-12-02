# #637 focused installer unit coverage implementation plan

**Base:** `cd6603aefcfe8403a1c962a94d604e8516a590d6`.
**Acceptance:** At least 631/701 lines and 220/244 branch exits in `install.py` using only installer unit tests. The focused baseline is 467/701 lines and 120/244 exits from 21 tests. The story’s older whole-Usage result remains historical.
**Structure:** Retain all existing tests and categories. Add separate fast-unit modules for runtime IO and verification, service control, and installer lifecycle. Keep production decisions real. Stub process invocation, service control, persistent storage, clock and native filesystem boundaries only as needed by each scenario, use fail-loud doubles on unauthorized operations, reuse immutable canonical payloads and reset mutable observations per test. Use literal input policies and externally observable outcomes or forbidden effects. Keep product source byte-identical. Use no coverage exclusions. Existing tests with pinned, isolated temporary inputs can remain.

## Slice A: Runtime inputs and preparation
- [ ] Add `test_install_runtime_unit.py`. Exercise independent wheel/metadata and descriptor custody failures, interpreter/subprocess refusal, runtime surface and fingerprint verification, reuse and fresh build behavior. Validate exact outputs or failures before invocation, partial-publication refusal, and retained artifact contents at the file/write boundary. Keep production parsing, layout, probe or preparation logic active for the scenarios that target it.
- [ ] Use simulated process observations and filesystem boundaries instead of running a real interpreter or venv. Use in-memory wheel bytes or small temporary private file fixtures for the focused functions under test.

## Slice B: Service control
- [ ] Add `test_install_agent_unit.py`. Exercise real registration read/write, owned job matching, stop retry/race/timeout, health validation, start refusal, and readiness wait using deterministic job/process snapshots and a virtual clock. Pin exact registration contents or replacement compare, operations requested at the supervisor boundary, ownership failures, and cleanup. Keep stdout-only captures, real sleep, process starts, and LaunchAgent integration outside this run.

## Slice C: Lifecycle transaction and public operations
- [ ] Add `test_install_lifecycle_unit.py`. Seed literal canonical plist and binary recovery records. Cover missing, corrupted, incompatible, and restored journals, exact previous-version bytes, backup proof, owner checks and failure ordering. Test activation with existing healthy job, first install and upgrade, including rollback, failure before publishing and commit after service readiness.
- [ ] Exercise public install, start, stop, restore and prune outcomes with only their external IO stubbed as appropriate. Cover dry-run preservation, orphan journal refusal, ownership changes, uninstall exactness, writer retry/identity checks, and backup/retained-version preservation. For each case pair successful result or stable refusal with a meaningful state or collaborator observation.

## Evidence and handoff
- [ ] Independently review this exact plan before test edits. Run the new modules and the frozen selection of 21 installer unit cases with only install.py in the coverage data. Keep each prior integration ID and each existing catalog row. Add exact new nodes as fast units on both hosts. Run Ruff lint/format and diff checks.
- [ ] Replay a few chosen regressions against isolated temporary source copies and require intended assertion failures. Record remaining lines/arcs and regenerate the stable local HTML report and JSON.

## Case matrix

Rows with several inputs use one parameter per independent failure. Run the frozen 21 baseline node IDs literally both before and after, and add only the dedicated new installer unit modules.

| Case and production mistake | Observable check |
| --- | --- |
| Archive accepts wrong name, missing bytes, case collision, unsupported member, directory, archive format or metadata tag | Refusal identifies the violated archive contract. A valid archive returns the expected complete payload. |
| Runtime input accepts a bad path, unsafe mode, descriptor or entry change, oversized read, or missing executable | Refusal before probe, owned descriptors close, and the exact input path is reported to the boundary. |
| Probe executes with ambient state or accepts runtime identity, package surface, version or schema drift | Stub observes isolated interpreter flags and environment. A mismatch cannot produce a usable runtime, and an exact valid probe returns its runtime. |
| Preparation rebuilds a valid hit, reuses mismatched retained bytes, or leaves partial installation | A reusable artifact skips venv creation. New preparation writes the approved bytes, launches only the virtual builder, verifies the published result, or leaves the runtime receipt unpublished when construction fails. |
| Registration write ignores compare-before-swap or leaves staged content after failure | The original registration stays intact or is replaced by the exact accepted bytes. Uninstall removes only the owned plist. |
| Service stop accepts an unrelated job, suppresses a failed stop while the job remains, or ignores deadline | Observe absent or preserved job state, exact stop requests, and virtual time at the supervisor boundary. |
| Health or start accepts wrong process, stale heartbeat, registration/runtime swap, or readiness timeout | Only a matching fresh process certifies readiness. Check activation request and refusal or bounded retry. |
| Recovery accepts a third canonical registration, a changed backup manifest, or a malformed journal | Original registration and journal remain byte-identical, and no service stop, start, or write occurs. |
| Recovery overwrites the wrong expected registration, restarts the wrong runtime, or clears the journal before successful restoration | Roll back to the exact prior bytes with the candidate as expected input. Restore load and disabled state. Failed restart keeps the journal. |
| Activation publishes after mutation, ignores an existing journal, skips backup on upgrade, or returns healthy while rollback was needed | Check the journal exists at mutation time, exact backup path and reported receipt, healthy idempotence, and preservation or rollback when a dependency fails. |
| Public install/start/stop unconditionally applies, skips recovery, or removes unrelated state | Dry-run keeps state, applied changes use exact inputs, refused states never reach writes, and stop versus uninstall preserves or removes only the owned registration. |
| Writer fence ignores retry, changed identity or pin checks | Record virtual retry and the four pin checks around allowed work. Changed identity or an exhausted writer deadline never enters the body. |
| Restore ignores an interrupted journal or registration change during its stopped callback | A valid request forwards the exact source. Each refusal preserves registration and aborts the restore boundary. |
| Prune accepts an invalid target, deletes in dry-run, or deletes the active or overlapping runtime | Check exact selected version, retained verified backup and wheel, and requested deletion of only the inactive version, with no delete for rejected or dry-run cases. |
