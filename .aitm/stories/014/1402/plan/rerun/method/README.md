# Reproduction notes

These are the coordinating scripts retained for audit. Do not run launch to verify evidence. It starts a paid review and expects a private working directory. No live configuration, tokens or keys are included. The lab drivers in each milestone folder are separate. The stage controller is in m1. Use the exact frozen revisions in the design and plan and new scratch directories.

D denotes the private working directory, S the #1402 story folder and P the planning checkout. T is trunk. Lab subdirectories m1 through m3 contain the corresponding published driver files. Raw provider envelopes and transport identifiers are private. That part of verify.py requires local access. Reports.py regenerates the expanded reports from raw trial outputs. The reports folder provides the reverse procedure. Pack.py assembles each packet from trial logs and its opening narrative. Absolute scratch paths in M3 diagnostics are represented by $X. The three packets contain the exact narratives and inventories.

The portable review folders reconstruct the accepted targets from numbered patches. For each folder, audit-all.py shows how to apply the manual identity mapping and policy. Session aliases preserve separation while omitting transport identifiers. Every request contains its original target. The Grok response files outside portable are verbatim reviewer output. Codex evaluated each response before recording a decision. In the M3 verdict 84a02a56 refers to the SHA256 digest of the Owner revision in the traces. The underlying synthetic revision starts with 4d9cc9d9 in the proof files.

The public script copies escape the first byte of sensitive-pattern search literals to avoid matching their own checks. The resulting byte values are unchanged.
