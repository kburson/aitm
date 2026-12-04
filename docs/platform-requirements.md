# Platform requirements for AITM Usage

AITM separates portable effort reporting from the native usage monitor. The
package ships one pure-Python wheel. Building a report, reopening an immutable
artifact, exporting a Core fixture, and parsing saved provider records use
standard Python, SQLite where needed, and Git. Ubuntu runs the default signed
PR gate and the installed-wheel effort suite. This covers portable report and
export logic. The focused Windows lane checks local NTFS inputs and exact redirected bytes from the installed effort command.

## Native requirements and their checks

| User requirement | Linux | macOS | Windows |
| --- | --- | --- | --- |
| Notice local transcript changes without scanning every payload. Recover safely when a watched directory disappears or events are dropped. | The monitor listens through inotify. The Linux suite exercises the watcher and recovery. | The monitor uses FSEvents and the native event loop. The focused macOS workflow exercises real events, dropped-event recovery, and callback teardown. | The portable effort commands are supported by fixtures. The native watch adapter returns an unsupported-platform error. |
| Keep private state and writer custody safe when a directory or file changes. | Check Linux ACLs, use the account state directory, and publish with `renameat2`. | Check Darwin ACLs, use the account Application Support directory, and publish with `renameatx_np`. The focused macOS workflow checks the ACL and atomic rename paths on the host. | The private filesystem adapter refuses ACL validation and confined opens. The portable effort CLI uses separate read-only inputs and binary output. |
| Capture claims about real Codex Desktop turn and child callbacks. | Parse saved hook payloads and retained transcripts in shared fixtures. | Verify actual callback delivery, shutdown, and recovery in the supported Desktop host when those integrations change. Use an app-enabled environment for that check. | Parse the same saved payloads and transcripts. A live Desktop claim needs evidence from the target client and host. |
| Reopen and export byte-identical results after installation or Git checkout. | The installed effort suite checks canonical bytes and digests. | The same wheel and shared fixtures apply. | Git checkout can convert LF to CRLF, and text stdout can alter line endings. The Windows job verifies the pinned rate-card digest and Core export bytes. The installed command builds and reopens a report on NTFS, writing canonical JSON and text with exact LF bytes. |

On Windows the pinned effort command requires exact directory and file spelling
for local rate cards and scope keys. It checks regular-file identity, rejects
reparse points and alternate data stream paths, and reads bytes within the same
limits as on POSIX. The Windows lane requires a case-insensitive NTFS volume
and exercises those checks with the installed wheel on Windows Server 2025.
The private POSIX ACL, writer custody, and watch guarantees remain platform
specific.

The Windows wheel job observes a separate run of the unchanged NTFS
tests. The observer launches its own Python process tree with Windows
debug events and matches executable paths and hashes from loaded image
handles. It records the selected Git engine, fixture phases, child exits, and
late descendants. A calibration child calls absolute Git with an environment
that omits Git trace settings. The calibration checks that a refused launch
produces no image event and that a separate non-Git process is visible.
Missing image identity, an incomplete lifetime, or inconsistent phase
evidence leaves the receipt unqualified. The job uses the same Windows
host and permissions for both NTFS runs.

## When to run a platform job

The separate native platform sweep runs the macOS and Windows jobs
against trunk. Manual recovery uses that same sweep. The Linux gate
supplies ordinary delivery evidence. Native qualification claims use
evidence from the corresponding host and feature.

The daily hosted category sweep runs on Linux. The APFS shadow
workflows, including **Scheduled full suite shadow**, are manual
diagnostics for historical comparisons outside the PR delivery gate.
The hosted macOS filesystem job covers filesystem behavior. Live Desktop
qualification needs an app-enabled host.

[Repository CI and verification](ci.md).

## External runtime qualification

These receipts identify the host, selected runtime, and operation that
were exercised. The REST and GraphQL receipts report their host versions
independently. Internal workflow decisions use fakes or retained
fixtures. Production endpoints and installed client behavior require
evidence for the specific target and capability.

| Adapter operation | Observed host and runtime | Qualification scope |
| --- | --- | --- |
| Local Git, refs and worktrees | Linux arm64, Git 2.43.0 and 2.51.2. macOS 26.7.2 arm64, Apple Git 2.50.1. | Linux qualified all 11 named Git witnesses. macOS qualified linked worktrees, private fetch, leased push and hook execution. Native file-transport evidence used SHA-1 repositories and actual Git helpers. [Matched host evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/694/retro/delivery.md) |
| Installed effort command on NTFS | Windows Server 2025 AMD64, Git 2.56.1.windows.1 and CPython 3.13.9. | Installed wheel, exact path and byte handling, refusal of unsafe NTFS inputs, and exact redirected report output. Windows private POSIX custody and filesystem watches remain unsupported. [NTFS delivery](https://github.com/kburson/aitm/issues/664) · [Matched Windows run](https://github.com/kburson/aitm/actions/runs/47279600684/attempts/1) |
| Filesystem custody and publication | Native POSIX operations on Linux and macOS. Hosted macOS filesystem checks use the pinned CPython 3.13.9. | State lock and append, confined input, ACL, no-replace and exchange. Linux uses descriptor-relative operations and renameat2; macOS uses Darwin ACLs and renameatx_np. Atomic replacement has the race limits documented in [CI](ci.md#core-workspace-filesystem). [Custody receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/659/retro/delivery.md) · [macOS native run](https://github.com/kburson/aitm/actions/runs/47123677281) |
| Filesystem watch | Native Linux inotify and macOS FSEvents. | Real delivery, event loss and recovery, directory-only observation, and teardown in their selected host lanes. Watch scheduling and unsupported backend behavior use fakes. [Watcher receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/663/retro/delivery.md) |
| SQLite index, effort and journal | Selected Python sqlite3 adapter on the verified package lanes. | Physical WAL isolation, rollback, contention, corrupt-state handling and schema upgrade. Query plans, settlement, recovery admission and scheduling use fakes. [Core index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/691/retro/delivery.md) · [Usage](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/692/retro/delivery.md) · [Journal](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/693/retro/delivery.md) |
| Local containment, launch and transport | Ubuntu x86_64 Bubblewrap 0.9.0 with CPython 3.13.9, offline Linux arm64 Bubblewrap 0.8.0, and scoped macOS launcher and UNIX-socket evidence. | Real descendant confinement on Linux, local install/start/removal and child cleanup, and a same-account socket round trip with bounded I/O on macOS. Launcher admission, peer refusal and scheduler behavior have fake-backed cases. [Containment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/684/retro/delivery.md) · [Launcher](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/686/retro/delivery.md) · [Transport](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/687/retro/delivery.md) |
| GitHub REST reads and reversible advisory writes | Darwin kernel 25.6.0 on arm64, CPython 3.13.9, and selected GitHub CLI 2.97.0. | Existing account and approved private synthetic fixture. Authenticated workflow, pagination and bounded archive reads, body-only update, exact restoration, and authenticated HTTP 403 under repository policy. Scope is the approved fixture, and REST PATCH does not supply a conditional-write guarantee. [REST evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/675/plan/rest-final-qualification.md) |
| GitHub GraphQL reads and bounded mutations | macOS product version 26.6.2 on arm64, CPython 3.13.9, and selected GitHub CLI 2.97.0. | Existing account and approved synthetic issue and branch. Outer and nested cursor traversal, issue field and dependency changes, expected-head update and stale refusal, and restoration by readback. Entire synthetic repository was removed after both GitHub qualifications. [GraphQL evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/676/retro/delivery.md) · [Verified fixture disposal](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/675/retro/delivery.md#fixture-disposal) |
| Client and provider qualification | Credentialless native process, OpenSSH and SQLite contracts. | Saved callbacks and transcripts establish fixture behavior for Codex, Claude and Grok. Live callbacks, Desktop and provider-extension behavior require an approved isolated client or provider target. [Client scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/689/retro/delivery.md) · [Core provider limits](ci.md#core-git-host-providers) |

Routine macOS and Windows lane requests use the [isolated native
sweep](ci.md#native-platform-sweep). A linked deferred receipt establishes
scheduling. Execution evidence establishes the qualified outcome.
