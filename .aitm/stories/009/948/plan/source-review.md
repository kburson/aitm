# Private installer directory disposition

Independent review refused the first candidate because recursive
removal reopened a quarantined directory by name after the inode
check. The corrected version traverses through the selected held
descriptor. It checks quarantined identity before traversal and at
final empty removal. Its regression proved that both directories
retain their contents after the tested post-detach substitution.
Interrupted cleanup restores a matching selected inode when the
original name is free and retains it in quarantine when occupied.
Concurrent changes to descendants fail closed.

Independent and cross-provider review passed corrected tree
`6ea5fdf3f4b3609cb7ccec3e3b38b1c8996a0f23`. The delegated disposition
accepts the corrected tree. Binary patch SHA-256
`351fb56e26d272a5139b6bdfb54508b4c2233adc5e00f8b14941557fca5f6727`.
The offline Linux installed-wheel run passed 258 focused cases and
the Linux-only catalog remains exact. Three direct fingerprints
retired with no additional adapter permissions.

[Signed Linux CI](https://github.com/kburson/aitm/actions/runs/47307412346),
[Core CI](https://github.com/kburson/aitm/actions/runs/47307412370) and
[effort portability](https://github.com/kburson/aitm/actions/runs/47307412552)
passed. Trusted verification passed for artifact 15827710309 and
archive SHA-256 `6b15f252b1dc551f7b5190b7f2d8d19bd8a93e48878c12525662063eecc4c00d`.
