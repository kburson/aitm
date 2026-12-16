# Delivery checklist for #1200

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T12:44:34.580Z **Planning** — No blockers. Retain 3.5 agent-hours for contract, fixtures and compatibility mapping. Owner metrics1200, no shared edits.
- 2026-12-16T12:44:36.198Z **Dev** — Isolated codex/1200-metrics from 0b66a462ae215f620148d3623d87ef32c203718f into trunk. Core baseline 4346 unit tests passed. Native admission clear. Require Core CI and applicable dashboard checks.
- 2026-12-16T12:51:47.596Z **Test** — [[Metrics 01] Define versioned delivery, effort and cost measures](https://github.com/kburson/aitm/pull/1212) into trunk. Head `d75015a229c4a59bdc18d0ef2fdc3f3915bc25e6`, tree `8a8f6b23f30aeda527741225aac509a62ed310a8`, base `0b66a462ae215f620148d3623d87ef32c203718f`. Defines the metrics v2 report, canonical exchange records and host ports. Includes independently calculated clock and effort examples, rejection tests and compatibility rules for existing delivery records. No rollout or historical field changes.

### Local validation for d75015a22

Codex worker metrics1200 began with red contract tests and supplied 67 passing focused cases. All 4,413 Core unit cases passed with five workers. 120 of 4,533 collected Core tests are integration (2.65%). Core Ruff lint and formatting passed. Six delivery regressions passed. Tooling passed 53 with five skips using the CI no-editable install after an editable install failed the isolation guard.

Coverage 7.17.2 with pytest-cov, branch mode and the same Core unit command on both trees showed 30,215/35,436 statements and 8,873/11,570 branches on clean trunk versus 30,531/35,763 and 8,950/11,652 on the candidate. New metrics code covered 316/327 statements and 77/82 branches. Both exceed 92%. Whole-package coverage increased to 85.37% and 76.81%. The repository unit-test floor counts unit test inventory separately from source coverage.

Ruling — retain half-even rounding to 18 decimal places for the serialized concurrency ratio. The original millisecond values remain available for independent recalculation.
- 2026-12-16T12:52:33.996Z **Dev** — First head d75015a22 failed [file checks](https://github.com/kburson/aitm/actions/runs/49800902395/job/153432496628). Markdownlint interpreted two leading issue references as headings. Correct the wording and rerun all candidate checks.
- 2026-12-16T12:53:18.294Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `f866839eca8bea729e66643232e411b6cbd57e9a`, tree `e62c6c70a3e390cee087c01d0439599ff0ef27e6`, base `0b66a462ae215f620148d3623d87ef32c203718f`. Reproduced both MD018 findings and passed the locked markdownlint check after wording fixes. No source edits.

The full locked file-check command passed locally after the wording fix and the hosted file-check job passed on f866839ec. The dashboard suite requires Dulwich, absent from the Core-only environment. Running it with the locked Usage project provided its test dependencies and passed 132 tests and 103 subtests.
- 2026-12-16T12:56:14.095Z **Dev** — Installed [Core wheel](https://github.com/kburson/aitm/actions/runs/49801160195/job/153433783880) on f866839ec rejected a source-only dashboard import in a new test. Preserve the v1 assertion in the standalone dashboard suite and the version refusal in Core.
- 2026-12-16T12:57:40.560Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `abd2807e879093aac69a3581e776378759716c54`, tree `b1f373ee2676fb827624f29113dca0859b442669`, base `0b66a462ae215f620148d3623d87ef32c203718f`. Kept separate Core v1 refusal and dashboard v1 behavior assertions. 4413 isolated Core and 7 dashboard delivery tests passed.

The corrected local Darwin installed-wheel run passed the 4,413 unit cases and the performance phase. The same candidate is undergoing [hosted Core validation](https://github.com/kburson/aitm/actions/runs/49801956396). This checkpoint leaves the integration and review gates open.

[Coverage attempt 1](https://github.com/kburson/aitm/actions/runs/49801956370/attempts/1) could not acquire a hosted macOS runner. GitHub cancelled inventory collection before any test ran there. Retried failed jobs on unchanged abd2807e8. All four Core Git integration shards passed.

All 17 local macOS installed qualification tests passed, including the isolated unit, performance and integration suites. The wheel run spanned 12:57:14–13:47:53 UTC on December 16. Local execution wall time includes unattended waits. The Linux wheel and the retried macOS inventory passed on GitHub.
- 2026-12-16T13:53:43.904Z **In review** — Hosted validation passed. Tested merge `0336561dd06b482573d047f7af04b8ab6dcb389f` from `0b66a462ae215f620148d3623d87ef32c203718f` and `abd2807e879093aac69a3581e776378759716c54`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49801955882)
- [Core test plan, Core wheel artifact, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core installed wheel (linux), Core installed wheel (darwin), Core Python, Core wheel qualification](https://github.com/kburson/aitm/actions/runs/49801956396)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49801956292)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49801956286)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49801956156)
- [tia](https://github.com/kburson/aitm/actions/runs/49801956055)
- [history](https://github.com/kburson/aitm/actions/runs/49801956275)
- [viewer](https://github.com/kburson/aitm/actions/runs/49801956740)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Collect full test inventory (darwin), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49801956370)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49801956883)

2026-12-16T13:58:05.592Z · [Independent Grok 4.7 review](reviews/pr-abd2807e8790-2.md) · [scope and usage](reviews/pr-abd2807e8790-2.json) · **FAIL** on `abd2807e879093aac69a3581e776378759716c54`. Direct off-platform review. No native GitHub approval supplied.

- 2026-12-16T13:58:41.872Z **Dev** — Resolve findings from review 2, then rerun exact candidate gates.

[First review invocation](reviews/pr-abd2807e8790-1.json) stopped without a verdict after reporting truncated input. One recovery completed with a substantive FAIL on abd2807e8. No further recovery on that candidate.

- Disputed the claimed default for Fact.previous. Line 95 declares a required nullable field without a default. The exact test named by the reviewer passed in isolation and runtime introspection confirmed the field is required. Preserve the explicit genesis null and add the inverse omission test.
- Confirmed a material contradiction in the supplementary finding. A 6,000,000 ms cycle accepted 6,000,000 ms Actual alongside 600,000 ms parked and 1,200,000 ms user-only. Reject inconsistent complete partitions on matching scopes and cutoffs. This requires a new source revision, full CI and a new candidate review.
- Add a shared-work golden case. Keep external evidence authentication separate from exchange parsing as required by the plan.
- 2026-12-16T14:00:38.310Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `5c3aa8dc0c92f86aa9e48f0ea283a64f1a44a18f`, tree `fb0cd6f1f1c6353aa7a8ec7e5f98928de6718915`, base `0b66a462ae215f620148d3623d87ef32c203718f`. Partition validation correction. Eight negative cases red before fix. 79 focused and 4425 isolated Core tests passed on rebuilt package. Metrics 96.71% statements, 94.19% branches. Whole Core 85.37% and 76.82%. Lint, format and file checks passed. Shared batch and required genesis null fixtures included.

[Coverage attempt 1 on 5c3aa8dc0](https://github.com/kburson/aitm/actions/runs/49814123348/attempts/1) exhausted the GitHub macOS runner queue without executing the inventory job. Retried the failed jobs only, on the same candidate.

[Attempt 2](https://github.com/kburson/aitm/actions/runs/49814123348/attempts/2) also ended before GitHub assigned a macOS runner. [Attempt 3](https://github.com/kburson/aitm/actions/runs/49814123348/attempts/3) passed the inventory and coverage gate on unchanged 5c3aa8dc0. The Linux wheel passed too.
- 2026-12-16T14:56:50.321Z **In review** — Hosted validation passed. Tested merge `2624da58d9e9f989246aaaa3d6d01e43bb41d6c7` from `0b66a462ae215f620148d3623d87ef32c203718f` and `5c3aa8dc0c92f86aa9e48f0ea283a64f1a44a18f`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49814123330)
- [Core test plan, Core wheel artifact, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core installed wheel (linux), Core installed wheel (darwin), Core Python, Core wheel qualification](https://github.com/kburson/aitm/actions/runs/49814123176)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49814123254)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49814122984)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49814123206)
- [tia](https://github.com/kburson/aitm/actions/runs/49814123181)
- [history](https://github.com/kburson/aitm/actions/runs/49814123800)
- [viewer](https://github.com/kburson/aitm/actions/runs/49814123162)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Collect full test inventory (darwin), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49814123348)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49814123284)

2026-12-16T15:01:24.155Z · [Independent Grok 4.7 review](reviews/pr-5c3aa8dc0c92-3.md) · [scope and usage](reviews/pr-5c3aa8dc0c92-3.json) · **FAIL** on `5c3aa8dc0c92f86aa9e48f0ea283a64f1a44a18f`. Direct off-platform review. No native GitHub approval supplied.

- 2026-12-16T15:01:43.039Z **Dev** — Resolve findings from review 3, then rerun exact candidate gates.

The new review of 5c3aa8dc0 confirmed the prior genesis finding was incorrect. It found a distinct undercount issue. Reproduced a 1 ms verified Actual on a 21,600,000 ms cycle without any exclusion evidence. Require exact reconciliation on every verified Actual, reject explicit partial or unknown exclusions and prevent omitted categories from explaining any residual duration. Preserve partial reports with no unsupported verified claim.
- 2026-12-16T15:04:10.351Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `65b3c0cdeba5b057b72d32e02ccb1a967d50d50c`, tree `e525826e6f58c0f6d102928fc5ab9070a3e573e5`, base `0b66a462ae215f620148d3623d87ef32c203718f`. Complete Actual now requires a fully accounted window and rules out explicit partial or unknown deductions. 95 focused and 4441 isolated Core tests passed. Coordinator independently checked 728 combinations of missing, partial, unknown and complete measures. Metrics coverage 96.83% statements and 93.62% branches, whole Core 85.38% and 76.83%. Lint, format and file checks passed.
- 2026-12-16T15:07:58.755Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `40db3ef9d5e0e31b9819552fec4c091ac166d7a9`, tree `32b57e770b922b35ab9eaf54d7355c50c2f9fb9f`, base `870a499af9562c4242d9a0b172f2930bcf4d0ab2`. Trunk advanced through PR #1214. Merged the new parent without changing metrics code. Verified the category catalog retained both additions and reran the 728 controls. Validate against the new Linux PR and independent scheduled native policy.
- 2026-12-16T15:19:43.054Z **In review** — Hosted validation passed. Tested merge `80339d7207c910ada8bee74a609e7e02dcd93d30` from `870a499af9562c4242d9a0b172f2930bcf4d0ab2` and `40db3ef9d5e0e31b9819552fec4c091ac166d7a9`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49828496374)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49828497091)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49828496378)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49828496283)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49828496207)
- [tia](https://github.com/kburson/aitm/actions/runs/49828496179)
- [history](https://github.com/kburson/aitm/actions/runs/49828496367)
- [viewer](https://github.com/kburson/aitm/actions/runs/49828495994)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49828496595)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49828496615)

2026-12-16T15:22:35.806Z · [Independent Grok 4.7 review](reviews/pr-40db3ef9d5e0-4.md) · [scope and usage](reviews/pr-40db3ef9d5e0-4.json) · **FAIL** on `40db3ef9d5e0e31b9819552fec4c091ac166d7a9`. Direct off-platform review. No native GitHub approval supplied.

- 2026-12-16T15:22:53.831Z **Dev** — Resolve findings from review 4, then rerun exact candidate gates.

The 40db3ef9d review identified a cross-population failure. Changing only view, subject or cutoff allowed the reported 100-minute delivery to coexist with 30 minutes excluded. All three cases reproduced. Require one story-wide delivery partition and separate effort views. The optional UnicodeDecodeError suggestion is already covered by ValueError inheritance.
- 2026-12-16T15:27:03.358Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `084fd6994cb1bb56d8cc0c8ed2d754afacba377a`, tree `9396138d89a5879557511a101c280e9852a7d311`, base `870a499af9562c4242d9a0b172f2930bcf4d0ab2`. Require explicit certified deductions and one delivery population. Enforce effort = engaged wall + overlap even with missing or partial measures. All 128 focused and 4474 isolated Core tests passed. Metrics coverage reached 97.11% statements and 94.07% branches. Whole Core 85.39% and 76.87%. Ruff, formatting and locked file checks passed. Independent enumeration passed 1178 delivery and 1000 effort controls. Owner authorized one additional Grok 4.7 review after CI.

[CI attempt 1](https://github.com/kburson/aitm/actions/runs/49832766623/attempts/1) failed the unchanged Usage inventory test test_native_inventory_rejects_raced_membership_and_replaced_inode. The isolated test passed locally on 084fd6994. This resembles the prior #522 failure. Root cause unconfirmed. Rerunning the whole CI workflow on the same revision for coherent evidence.

[Full CI attempt 2](https://github.com/kburson/aitm/actions/runs/49832766623/attempts/2) passed at unchanged 084fd6994.
- 2026-12-16T15:38:22.373Z **In review** — Hosted validation passed. Tested merge `0311d201fb5a7c21d51c0233f636811b20a575a5` from `870a499af9562c4242d9a0b172f2930bcf4d0ab2` and `084fd6994cb1bb56d8cc0c8ed2d754afacba377a`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49832766623)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49832766448)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49832766428)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49832766478)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49832766447)
- [tia](https://github.com/kburson/aitm/actions/runs/49832766432)
- [history](https://github.com/kburson/aitm/actions/runs/49832766427)
- [viewer](https://github.com/kburson/aitm/actions/runs/49832766673)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49832766531)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49832766442)

2026-12-16T15:42:22.876Z · [Independent Grok 4.7 review](reviews/pr-084fd6994cb1-5.md) · [scope and usage](reviews/pr-084fd6994cb1-5.json) · **FAIL** on `084fd6994cb1bb56d8cc0c8ed2d754afacba377a`. Direct off-platform review. No native GitHub approval supplied.

- 2026-12-16T15:42:42.796Z **Dev** — Resolve findings from review 5, then rerun exact candidate gates.

Owner-authorized Grok review on 084fd6994 completed with FAIL. No further review authorized for this story.

1. The nullable genesis finding is factually incorrect. Fact.model_fields["previous"].is_required() returned true on this head. Executing test_event_wire_is_independent_of_core_python_types passed both the byte-identical explicit null and rejection after deleting the key. No behavior change justified.
2. Reproduced missing pickup with cycle first lacking both endpoints, cutoff 60000 and observed partial Actual 60000. The report accepted the subtotal without any observed cycle. Limit incomplete windows to cycles with evidenced pickups. This is a material defect even though the total is partial.
- 2026-12-16T15:45:14.706Z **Test** — Replacement [PR #1212](https://github.com/kburson/aitm/pull/1212) into trunk. Head `f7fca23dc46f8ba72248e6c5a77cb5734143418f`, tree `58b355e2f1f70b5fc88b8c3708117faf7c456d41`, base `870a499af9562c4242d9a0b172f2930bcf4d0ab2`. Require evidenced pickup for partial delivery, gross and closed gaps. 164 focused and 4510 isolated unit tests passed. Coordinator checked 168 boundary controls, 1178 delivery and 1000 work controls. Metrics 97.16% statements and 95.97% branches. Whole Core 85.40% and 76.89%. Ruff, format, file checks and diff clean. One independent Claude review authorized after passing CI.

[Coverage attempt 1](https://github.com/kburson/aitm/actions/runs/49836817358/attempts/1) encountered the same unchanged inventory test failure on f7fca23dc. The isolated case passed locally. Rerunning that workflow without changing the candidate.
- 2026-12-16T15:57:51.442Z **In review** — Hosted validation passed. Tested merge `1cfd74cc4a96a3dee4b17b9b459b8e76f343116b` from `870a499af9562c4242d9a0b172f2930bcf4d0ab2` and `f7fca23dc46f8ba72248e6c5a77cb5734143418f`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49836817005)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49836817014)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49836816985)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49836817069)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49836817300)
- [tia](https://github.com/kburson/aitm/actions/runs/49836817462)
- [history](https://github.com/kburson/aitm/actions/runs/49836817063)
- [viewer](https://github.com/kburson/aitm/actions/runs/49836817967)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49836817358)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49836817203)

2026-12-16T16:01:48.969Z · [Independent Claude review](reviews/claude-f7fca23dc46f.md) · [receipt](reviews/claude-f7fca23dc46f.json) · **PASS** on `f7fca23dc46f8ba72248e6c5a77cb5734143418f` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

Carry forward optional review notes on membership identity and typed references to #1201–#1205, shared scope conservation to #1205, decision and checkpoint validation to their consuming gates, and rounding ties to #1208.
- 2026-12-16T16:06:26.103Z **Done** — Trunk 8d3c1f322ab745d3722d93552fe0c1c84eab9b39 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T16:02:51Z. [Delivery record](../retro/delivery.md).
