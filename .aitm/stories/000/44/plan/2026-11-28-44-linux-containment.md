# #44 Linux contained verification

[C37 scope](../story.md) · [Verified EP12 Dev admission](../../../004/481/plan/2026-11-28-manual-admission.md) · [C35 delivery](../../42/retro/2026-11-28-42-delivery.md) · [C36 delivery](../../43/retro/2026-11-28-43-delivery.md).

Rank 30 follows #42 and #43, both Closed/Completed and Done. Project 24 read parent #481 in Dev before child Planning. Base `42aa553d368bc183320c3a0139333179fec44c9c` has tree `4f0e8d83e75a6964930ae95a4ce35d345cdba61d`.

1. Use Bubblewrap's required user, mount and network isolation without an unisolated fallback. Bind sealed source and the verified runtime read-only. Allow writes in a dedicated scratch bind. Drop capabilities and prevent nested user namespace creation.
2. Probe on actual Linux and distinguish helper absence or denied kernel support from positive enforcement. A disposable non-root Linux container can provide the positive fixture without changing host sysctls or global permissions. The default container namespace fixture reports denial.
3. Qualify the real installed init, doctor and test routes with one external-contract integration node. Prove absent undeclared content, isolated network, read-only source and dependency mounts, writable scratch, and inherited restrictions. Retain the separate captured-export case. Use deterministic tests for profile path, mounts and assurance states.

This manual Planning pickup records accepted scope applicability. Runtime transition and implementation clock are both false.

Project 24 read Dev for both #481 and #44 at `2026-11-28T20:18:54.598905+00:00`, after the separate child Planning checkpoint. Runtime transition and implementation clock are both false.
