## 2026-12-16 · #1208 implementation retrospective and signoff

**Agent** Codex worker `metrics1208`, implementation owner for #1208.
**Attempt** Story attempt 1, one correction and two independent review rounds, delivered through [PR #1224](https://github.com/kburson/aitm/pull/1224).
**Verdict** PASS with high confidence for controlled projection, reconciliation and recovery.

I verified that merge `14c714efeba50eeb256dec5bb2438f13650aaa7c` is in the ancestry of `origin/trunk`. Its second parent is the reviewed head `7de9db0d3d85e15f19cc35280453e6ca91566416`. Both have tree `1613d197b2c2cae2c80ca8cd1b004c6be2975b06`. I read Claude Sonnet 5.5’s independent source review PASS. The coordinator verified 29 hosted successes separately. Native GitHub approval was absent.

### Design, plan and results

The implementation follows #1199 design section E and the #1208 plan. It protects historical rows and Estimate basis, rounds integer durations once using half-even, and stages Actual, Agent Effort and verified Cost with independent coverage. The controlled host requires exclusive authority and atomic receipt and field updates. Consumers verify the matching current revision by fresh readback. Legacy dashboard writes recheck ownership after reading.

The final source run passed 108 tests. The projection module covered 156 of 156 statements and 58 of 58 branches. The installed provider passed 66 pinned legacy cases and the unsupported-capability check. The separate candidate Core run passed all 31 cases in `test_metrics_projection.py`. Ruff and diff checks passed. Four synthetic #1207 reports reconciled and rolled back. The root and child read back 5.0000 and 1.0000 hours. Partial measurements stayed blank.

### Misses and lessons

My first candidate left an intent active after rollback before the first field edit. It also treated a complete bill at an earlier usage cutoff as current. The correction records an explicit release, verifies successor publication after interruption, and enforces matching cutoffs for all three measures. The billed fixture retains 0.000020 USD at 25 ms in its source. Board Cost stays blank with unknown coverage at the 18,000,010 ms report cutoff. An equal-cutoff control publishes the bill.

Future recovery tests should prove the next publication succeeds as well as checking restored values. Test independent source watermarks even when coverage is complete. The host simulation exercised restart from saved state. Process durability, hosted parity, live activation and epic qualification remain outside this signoff. Unproven predecessor links, changed authority and concurrent edits require reconciliation.

### Partial timing

On 2026-12-16 UTC my observed work windows were 21:21:19–21:25:51 for implementation and 21:40:33–21:42:15 for correction. No owner waits were recorded in those windows. The merge commit timestamp was 21:59:29 and signoff verification began at 21:59:49. These partial observations include tool execution. They do not establish continuous engagement, exact agent-hours or independent delivery acknowledgment.
