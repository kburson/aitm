# #1442 · C1 planning checkpoint

24 December 2026 UTC. Codex owns planning. Kendrick approved C1 design and patch planning only. No implementation attempt or delivery clock has begun. #1441 closed completed. Project rank 339. Initial native admission returned no holds, infrastructure issues or queue. Baseline and audit pins are in the [plan](changes.md).

- [x] Match [design](../design/c1.md) and proposed scope to the accepted C1 audit, including both lazy imports, the registry identity evidence and the untested positive recovery path.
- [x] Submit both documents together for independent assessments, with a separate verdict requested for each.
- [x] Resolve material findings, record the exact reviewed revisions and stop for the owner.
- [x] Separate implementation authority received after the planning checkpoint. See below.

## Independent reviews · round 1

[First packet documents](https://github.com/kburson/aitm/tree/0a8725606126288f11bdfc1aefea9938e12edcbc/.aitm/stories/014/1442). Both Grok 4.7 High and Claude Opus 5.5 High accepted the design and requested plan revisions. The design review closed at SHA-256 f259cbbeb8d20b8892d40f19ec005a781d4d39ef531ca81fe0a110477eed1b91. Initial plan SHA-256 4ede9eb9cebc02b79be753991c94b7959dcbcac506b2d356da4e97a30bac4a04.

Both asked for exact rollback evidence. Claude also requested isolated registry setup, retained failing test receipts, explicit hosted refusals, recovery test IDs and clear merge authority. Grok requested a module-level source assertion and initialization order checks. An in-place substitution would fail Core's import sorting rule. A read-only Ruff check on standard input identified the position immediately after machine.rework. Change only that line's position and guard the initialization sequence. No file in trunk was edited.

## Independent reviews · round 2

[Reviewed documents](https://github.com/kburson/aitm/tree/788a0bf579ab496e8f6cd50dd0aa447532a33bab/.aitm/stories/014/1442). Revised plan SHA-256 a3e9102cbf585733f7ac6028f2338dc28fdd357e849627e0888db485573fafdb. The accepted design is unchanged. Both readers confirmed receipt through the end of each packet. No remaining material plan finding.

| Reviewer | Design | Plan | Final disposition |
|---|---|---|---|
| Grok 4.7 High | Accepted round 1 | Revised then accepted round 2 | Accepted the sorted import, isolated registry proof, refusal tests and full reversal requirements. |
| Claude Opus 5.5 High | Accepted round 1 | Revised then accepted round 2 | Confirmed all material findings resolved. Clarifications below. |

Independent direct CLI assessments used high effort, reported models grok-4.7-build and claude-opus-5-5. Primary registration was unavailable. No broker receipt or native PR approval. Responses and provider usage retained privately. These were document reviews only. Codex verified the file hashes, links, current import sites, absence of the proposed test files, ordered ID digest and product pin. The future execution matrix has not been run for a candidate.

### Nonblocking notes for a future implementer

- The lifecycle line number denotes the original import. Only the replacement moves, between machine.rework and machine.source_guards. Account for the earlier slots import and removal of six incidental dependencies. Investigate every additional initialization difference before proceeding. Run the full configured Ruff check and format check on the five paths as well as the targeted sort check.
- Retain receipts for test_cold_lifecycle and test_deferred_registry_source with parameter IDs recovery and activation, alongside the passing test_registry_identity. Keep the test digests stable across original, changed and reverted wheels. Any future implementation grant should include planning evidence publication.
- PublicationResult in providers/githost.py has no reason field. Assert unsupported on publish and the exact reason only on perform_managed.
- C2, C3 and C4 are all outside this change. The unmodified forwarding API, both lazy sites and the real recovery baseline remain mandatory.

**Stop at Planning.** The owner has not authorized implementation. Return the reviewed documents for a separate decision. No product or test edits, implementation worktree, PR, merge, release or closure.

## Implementation authorization · 24 December 2026 UTC

Kendrick approved the C1 design and implementation plan and directed implementation of C1 only with Grok 4.7 High and Claude Opus 5.5 High review before merge. This supersedes the planning stop above. Codex owns implementation, verification and closure. Attempt 1. Estimate M, three agent-hours including the three offline matrices. Base 6fb3d9018b1bfb27c32b715683b2fd0d11de1340 on trunk. Planning b6cf8913eb3fa33dd0ab480d579f7d82326b8d84. Branch codex/1442-c1-registry. Reviewed design and plan hashes match. Clean preflight, #1441 closed, native admission clear. Rechecked the three callers and test paths. No supported rebinding identified. No other candidate, new authority, release or production test.

[Test evidence and red receipts](c1-evidence.md) · [PR #1444](https://github.com/kburson/aitm/pull/1444). Ruling: accept the explained cold import of aggregation disappearing along with its managed consumers. Explicit aggregate imports and synthetic aggregate delivery passed. The observed movement of machine.actions follows the relocated machine.slots dependency. Registry results matched. Await hosted checks, independent review and disposable reversal.

### Attempt 1 · hosted gate returned to Dev

[Integration cap and coverage gate](https://github.com/kburson/aitm/actions/runs/51653195289/job/159665421935) rejected 6ebc607a99ddfea591a31dc3bf920323097c83f2 for unclassified Core tooling tests. docs/ci.md requires inventory maintenance. The approved plan omitted the four node IDs. Keep gate enforcement and all regression assertions intact. No merge on this result.

### Off-platform code consultation · 24 December 2026 UTC

Grok 4.7 High and Claude Opus 5.5 High independently **accepted the five-file patch** at 6ebc607a99ddfea591a31dc3bf920323097c83f2, tree cd601aea70abb9489997231f65dac5e96b1a07b6. Both confirmed complete receipt. Both used direct CLI text review without tools or test execution. Packet SHA-256 ab8680dd1b25240070b6dbecf9bb0d04c8dd17610a5bce20bdb46eef90b3638d includes the base-to-head diff, evidence, design, plan and a separately labeled proposal for the missing classifications. No broker receipt or native GitHub approval. The failed CI gate remains open. Fresh review of a passing replacement head is required.

Both reviewers found no blocking product defect. Both flagged the need for an owner decision on the four local-integration rows. The proposed inventory parsed successfully against all 63 collected cases, including both parameter IDs. No authorization inferred. Both suggested freezing the complete set of managed imports. Retain the six explicit exclusions plus the two required imports for the approved contract, and compare the complete order in the differential checks. Claude also noted the intentional registry digest maintenance cost and coupling to the private guard sentinel. Both are deliberate for the pinned characterization.

### Attempt 2 · 24 December 2026 UTC

Kendrick expressly approved four local-integration entries in tools/ci/core_tooling_categories.tsv with the 8% cap retained. This is the only exception to the five-file allowlist and integration constraint in the [approved plan](changes.md). No new test cases beyond the planned eight. No gate change. Exact replacement head 577adadc4c500ac7491b4a3db218b3a894173d85, tree 8221e0fbdeb5316ddaaeeee4b602958cbebdcd73, same base. Pushed as a follow-up to preserve published history. Deliver as one reversible slice. Only four rows added since the first head.

Local retest with the same installed wheel passed 62 cases with five Linux skips. All 63 tooling IDs matched the parsed inventory. The threshold still accepts 8 of 100 and rejects 9. All packages are byte-identical to the tested first head. Reverting the inventory commit in isolation restored the tested five-file tree. Reverting the product commit then restored the previously verified baseline tree exactly. The archived replay inputs and package matrices remain unchanged. Require fresh CI and independent review on this revision before delivery.

Hosted CI passed 29 jobs with five inapplicable release, published-wheel and Pages jobs skipped. [Required gate](https://github.com/kburson/aitm/actions/runs/51667142082/job/159711165408) passed 595/10,747 (5.54%) and the coverage floor. GitHub test merge 2466b06b0956bd22258f1683cbbea216a125664e has tree 8221e0fbdeb5316ddaaeeee4b602958cbebdcd73. Trusted verifier correctly held on the inventory control pending independent review of that tree. Rerun with reviewed tree before merge.

### Final independent review · 24 December 2026 UTC

[PR #1444](https://github.com/kburson/aitm/pull/1444) head 577adadc4c500ac7491b4a3db218b3a894173d85 against 6fb3d9018b1bfb27c32b715683b2fd0d11de1340. Tree 8221e0fbdeb5316ddaaeeee4b602958cbebdcd73. Owner authorized the inventory exception and delivery.

- **Grok 4.7 High accepted** all six paths including the CI control for one squash. No blocker. Retain scoped cold import assertions. Exact order is a separate before/after comparison.
- **Claude Opus 5.5 High accepted** the same six paths and tree for one squash. No blocker. The private guard sentinel, two required managed modules and ordered 32-slot digest are intentional characterization constraints. Reassess when their contracts change. Version and placement checks remain in the separate registry comparison.
- **Independent Codex whole-branch review accepted** that tree with no blockers. Read-only source review and diff check.
- Direct off-platform CLI consultations, no broker receipt or native approval. Both models confirmed full receipt of the same diff, design, plan, owner amendment and evidence. Neither executed tests. Packet SHA-256 eea9f13ac5bdb9bf3505c52f00e2b6ebddaf6b5f142be8f2605604f2cfb4eb46.
- [Authenticated CI](https://github.com/kburson/aitm/actions/runs/51667141907/attempts/1) passed the trusted clean base verifier with the exact independently reviewed tree. GitHub reported a clean merge and no native approval requirement.

| Replacement check | Result |
|---|---|
| [python-base](https://github.com/kburson/aitm/actions/runs/51667141907/job/159710261847) | SUCCESS |
| [Core test plan](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710264179) | SUCCESS |
| [Core release candidate](https://github.com/kburson/aitm/actions/runs/51667141941/job/159710262014) | SUCCESS |
| [agent-cost](https://github.com/kburson/aitm/actions/runs/51667141981/job/159710260987) | SUCCESS |
| [github-provider](https://github.com/kburson/aitm/actions/runs/51667141937/job/159710260774) | SUCCESS |
| [tia](https://github.com/kburson/aitm/actions/runs/51667142138/job/159710260778) | SUCCESS |
| [history](https://github.com/kburson/aitm/actions/runs/51667142016/job/159710260939) | SUCCESS |
| [viewer](https://github.com/kburson/aitm/actions/runs/51667141956/job/159710261181) | SUCCESS |
| [Measure core coverage](https://github.com/kburson/aitm/actions/runs/51667142082/job/159710261187) | SUCCESS |
| [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/51667142176/job/159710261110) | SUCCESS |
| [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/51667142082/job/159710261776) | SUCCESS |
| [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/51667142082/job/159710261470) | SUCCESS |
| [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/51667141941/job/159710408871) | SKIPPED |
| [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/51667142176/job/159710264007) | SKIPPED |
| [python](https://github.com/kburson/aitm/actions/runs/51667141907/job/159710261304) | SUCCESS |
| [Core wheel / Core wheel artifact](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710264827) | SUCCESS |
| [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/51667142082/job/159710261635) | SUCCESS |
| [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/51667142082/job/159711168736) | SKIPPED |
| [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/51667142176/job/159710264834) | SKIPPED |
| [quality](https://github.com/kburson/aitm/actions/runs/51667141907/job/159710261882) | SUCCESS |
| [Core wheel / Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710345505) | SUCCESS |
| [file-checks](https://github.com/kburson/aitm/actions/runs/51667141907/job/159710261840) | SUCCESS |
| [Core wheel / Core wheel qualification](https://github.com/kburson/aitm/actions/runs/51667141991/job/159711181700) | SUCCESS |
| [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/51667142082/job/159711165408) | SUCCESS |
| [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/51667142082/job/159711169623) | SKIPPED |
| [collect-evidence](https://github.com/kburson/aitm/actions/runs/51667141907/job/159711870724) | SUCCESS |
| [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451222) | SUCCESS |
| [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451171) | SUCCESS |
| [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451197) | SUCCESS |
| [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451205) | SUCCESS |
| [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451240) | SUCCESS |
| [aitm-ci](https://github.com/kburson/aitm/actions/runs/51667141907/job/159711976943) | SUCCESS |
| [Core Linux containment](https://github.com/kburson/aitm/actions/runs/51667141991/job/159710451154) | SUCCESS |
| [Core Python](https://github.com/kburson/aitm/actions/runs/51667141991/job/159717004462) | SUCCESS |

[Verified delivery and retrospective](../retro/close.md) · [Agent Cost](../retro/cost.md)
