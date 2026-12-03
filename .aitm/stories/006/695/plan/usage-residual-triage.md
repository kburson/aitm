# Usage filesystem and SQLite residual triage

Read-only audit at `467d63274f958280914e486464541d5651d6d329`. These four source files have 30 legacy filesystem fingerprints. Their SQLite opening, copy, and transaction operations use the selected SQLite adapter. Several remaining fingerprints describe operations already inside a native custody boundary.

| Source | Observed ownership | Bounded follow-up |
| --- | --- | --- |
| `backup.py` | Backup publication still opens, stages, syncs and removes directly. Restore queue validation directly lists a pinned directory. | Up to four hours for publication custody through the selected filesystem, retaining existing authority and retry behavior. Reuse the native bundle and no-follow witnesses for final publication, with fake failure and collision cases. A separate one-hour queue enumeration slice can use the selected listing method and a fake workflow test. |
| `_monitor_journal_store.py` | Genesis and database publication perform filesystem creation and descriptor synchronization directly. SQLite checkpoint and transactions use the selected SQLite adapter. | Up to four hours for filesystem custody through the selected descriptor, mode and parent sync operations. Reuse native genesis/reopen and unsafe-sidecar witnesses. Keep database and retry policy fake-backed. |
| `_isolated_qualification.py` | Specialized executable custody owns exact mode, inode, ACL and bytes, with the concrete filesystem fixed at the pilot boundary. | Three hours for selectable custody preserving exact mode, allowlist and no-clobber guarantees. One minimal inert-file native witness and isolated fake digest policy cover the interaction. Provider execution belongs to the explicitly authorized qualification. |
| `process_identity.py` | Seven `/proc` fingerprints are already reached through NativeProcessObserver operations. | Up to one hour to record exact native helper ownership and preserve the existing credentialless native custody and fake identity-drift witnesses. |

PR #788 owns the 15 Usage snapshot export rows. Its independent review found that selection must also reach the routine's pin, identity, ACL and descriptor checks. The separately located legacy effort reads remain a distinct source family.
