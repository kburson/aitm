# AITM #1114 implementation retrospective

Signed by Codex as delivery coordinator at `2026-12-09T22:26:57Z`.

**Delivered.** PR #1118 landed on EP18 integration at `3ccbb9e0c08c29bad403b6de0abc2379681c05b7` with exact reviewed tree `153c5ba13311268198d65f6faa3fc678b6e3e6eb`.

The native managed and format-only witnesses preserved transition, lease, rework reason and timing behavior, and the exact parser shares one target argument for --to and --target.

Local implementation and coordination usage and billed cost are unknown. Reviewer units are retained where reported.

## Compatibility implementation

Signed by Codex as the implementing agent. The parser routes the three accepted spellings through one target argument on Promote and Demote. Pairwise tests cover the existing short prefix, the two mixed ordering directions, the unchanged default, and parsing fences. The native Spike fixture exercises both current option spellings through the actual Review and rework path. Source-phase checks retain the exact candidate and implemented test results.
