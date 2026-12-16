# Delivery checklist for #1202

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T16:07:00.464Z **Planning** — Verified #1200 on trunk. Retain 4 implementation agent-hours for Usage enrollment and durable journal including new test catalog entries. Separate Codex owner metrics1202. Parallel with sibling, no shared edits.
- 2026-12-16T16:07:01.935Z **Dev** — Isolated codex/1202-metrics from trunk 8d3c1f322ab745d3722d93552fe0c1c84eab9b39 targeting trunk. Clean baseline 102 capture and watcher tests passed. Admission clear. CI then independent review required.
- 2026-12-16T16:14:53.194Z **Test** — [[Metrics 03] Enroll delivery sessions at pickup and recover missed boundaries](https://github.com/kburson/aitm/pull/1218) into trunk. Head `f8cae09b396307acdb928ebfb000d5a69c47e452`, tree `cf851695151f106281fe2cff0fcef8e8c34ea7d9`, base `8d3c1f322ab745d3722d93552fe0c1c84eab9b39`. Add opt-in scoped delivery enrollment and a durable local journal with host-provided authority. Record original receipt times and scope gaps, recover missed acknowledgments and preserve existing v1 capture.

18 focused and 102 adjacent cases passed. All 287 lines and 92 branches covered in the new modules. Ruff check and format passed. Broader run before the last two additions had 3,315 passes, one skip, three failures and one error. Two monitor journal cases passed on isolated retry. Two native FSEvents failures in test_host_watch reproduced on unchanged 8d3c1f322 with six passing and two failing in both baseline checks. Native validation remains incomplete.

[Sanitized synthetic enrollment](enrollment.json) round-tripped through the Core plan, fact and checkpoint codecs byte for byte. Separate recovery test in ms recorded pickup 10, approval request 11, owner block 12, tool 13–14, grant 15, owner unblock 16, issue close 17, verification 18 and notification 19. Send timeout and restart suppressed a duplicate send. Independent channel acknowledgment retained timestamp 57. Terminal checkpoint 11 at cutoff 60 showed no gaps. Deployment still needs host-supplied authority and private storage.
- 2026-12-16T16:20:48.415Z **Test** — Replacement [PR #1218](https://github.com/kburson/aitm/pull/1218) into trunk. Head `f2c204e970fa9456305dc1549217e6c11d5da082`, tree `74ec175332df4e7b4450f33eec7d52550275a379`, base `436d24b9654fdb31e9bde24e63720e7949013f7a`. Integrated #1216 from updated trunk. 18 focused tests passed after the catalog merged cleanly.
- 2026-12-16T16:31:30.363Z **In review** — Hosted validation passed. Tested merge `53a13df5c82c8a7286bee1d454676cdc1e2e0c33` from `436d24b9654fdb31e9bde24e63720e7949013f7a` and `f2c204e970fa9456305dc1549217e6c11d5da082`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49844751997)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49844752416)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49844752148)
- [Effort fixtures (ubuntu-24.04)](https://github.com/kburson/aitm/actions/runs/49844751905)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49844752177)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49844752766)
- [tia](https://github.com/kburson/aitm/actions/runs/49844752137)
- [history](https://github.com/kburson/aitm/actions/runs/49844752224)
- [viewer](https://github.com/kburson/aitm/actions/runs/49844751908)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49844751863)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49844751919)

2026-12-16T16:35:59.297Z · [Independent Claude review](reviews/claude-f2c204e970fa.md) · [receipt](reviews/claude-f2c204e970fa.json) · **FAIL** on `f2c204e970fa9456305dc1549217e6c11d5da082` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T16:36:05.734Z **Dev** — Resolve prospective pickup continuity, duplicate acknowledgments and review test gaps before a new candidate.

Correction b6b791945 preserves the authenticated pickup across prospective revisions and accepts a genuine child pickup separately. It holds repeated acknowledgments and notifications across revisions, preserves exact replay and rejects forks. The tests now reach an in-window clock reversal, compare persisted switch boundaries, exercise revoked authority, validate tree membership and load the Core-verified fixture. IDs remain globally unique because Core resolves causal links by bare event ID. Invalid payloads stay private. Recovery of external side effects remains with #1207. All 32 focused and 102 adjacent tests passed, covering 404/404 statements and 142/142 branches in new modules. Ruff lint and formatting passed. The broader native suite was not rerun for this correction.

Cross-story correction e9e80e53b accepts authenticated host boundaries without an invented worker identity. Actor events require a valid identity. The nine-packet Core fixture covers a plan, root and child pickup, approval, notifications, acknowledgments and a checkpoint. The final targeted run passed 137 cases, covering all 417 statements and 148 branches. Ruff passed.
- 2026-12-16T16:54:44.437Z **Test** — Replacement [PR #1218](https://github.com/kburson/aitm/pull/1218) into trunk. Head `e9e80e53b168c1484b46eb5bb2957d57eab115e0`, tree `7cf409e83191b9469aed7f4cecb76456ff9aca12`, base `436d24b9654fdb31e9bde24e63720e7949013f7a`. Preserve verified pickup across revisions and host-only boundaries. Correct acknowledgment replay and validate canonical Core fixtures. 137 tests passed locally.

The coordinator sent Core-encoded pickup (10 ms), notification (19 ms) and acknowledgment (57 ms) through the Usage journal and decoded the stored facts in #1201. Reduction showed 47 ms elapsed and unknown worker effort. These synthetic receipts do not supply production terminal authority.
- 2026-12-16T17:05:30.179Z **In review** — Hosted validation passed. Tested merge `8290a7ec60d7d0d02452bed3e7d82f635ad4f452` from `436d24b9654fdb31e9bde24e63720e7949013f7a` and `e9e80e53b168c1484b46eb5bb2957d57eab115e0`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49852163230)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49852163289)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49852163310)
- [Effort fixtures (ubuntu-24.04)](https://github.com/kburson/aitm/actions/runs/49852163198)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49852163161)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49852163508)
- [tia](https://github.com/kburson/aitm/actions/runs/49852163196)
- [history](https://github.com/kburson/aitm/actions/runs/49852163217)
- [viewer](https://github.com/kburson/aitm/actions/runs/49852163288)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49852163187)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49852163176)

2026-12-16T17:11:19.440Z · [Independent Claude review](reviews/claude-e9e80e53b168.md) · [receipt](reviews/claude-e9e80e53b168.json) · **PASS** on `e9e80e53b168c1484b46eb5bb2957d57eab115e0` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.
- 2026-12-16T17:18:25.897Z **Done** — Trunk 038a875c433607beea835d96415065338cade132 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T17:18:21Z. [Delivery record](../retro/delivery.md).
