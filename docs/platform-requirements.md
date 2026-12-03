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

The macOS and Windows workflows run on PRs that touch the implementation or
tests behind their specific checks. They also support manual dispatch for a
change in a shared dependency or for release qualification. Workflow-only
macOS edits receive Linux workflow validation and can be dispatched manually.
Apply native
evidence to the feature being qualified. For an ordinary portable change, the
Linux gate supplies the delivery evidence.

The daily hosted category sweep assigns shared cases to Linux and retains
Darwin for native and Darwin-only cases. The APFS shadow workflows, including **Scheduled full suite shadow**, are
manual diagnostics for historical comparisons outside the PR delivery gate.
The hosted macOS filesystem job covers filesystem behavior. Live Desktop
qualification needs an app-enabled host.

[Repository CI and verification](ci.md).
