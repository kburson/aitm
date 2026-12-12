# Independent revised exact-file review for AITM #70

Reviewer: OpenAI Codex GPT-6, independent read-only agent `/root/c53_plan_review`. This is the single re-review of the five findings in `plan-review.md`.

| Artifact | SHA-256, verified from local bytes | Verdict |
| --- | --- | --- |
| 2026-12-12-70-core-release-design.md | `6a3e678af238ad86b53115aba6668cca2a77f2833b3ee4300d26fa6739ad59f0` | PASS |
| 2026-12-12-70-core-release-plan.md | `f4efed62952d372b0a27edcb14cfd1cdba7f25b8f4f690ca16a219e2a2d87079` | PASS |

1. The controller uses authenticated `GITHUB_SHA`. The manual candidate runs C59 in the exact admitted source archive, and the plan tests differing controller and target trees and rejects missing or nonancestor commits. Independent candidate evidence supplies the expected wheel digest. The publish job independently verifies the manifest and each transferred file.
2. The release roster contains the wheel, locked requirements, and canonical release manifest. The observed receipt retains the release ID, verified tag commit, publishing run, and the authenticated identity, length, digest, and URL for each asset. The plan covers roster validation, changed recipe bytes, incomplete draft recovery, and published replay.
3. The exact run name correlates the version, source, and approved digest. The design requires reading queued, active, and terminal attempts and exact release and draft state after an uncertain dispatch. An unresolved lookup holds.
4. An absent tag is valid for an exact draft target. An existing tag must resolve to the approved commit before mutation, and published success requires verified tag readback. Plan task 2 covers refusal, incomplete draft, published replay and uncertain mutations.
5. The plan names the required workflow fixture and affected C59 fixture and gives their exact locked invocation. Its named executing-plans workflow requires test-first execution. It also requires Ruff, actionlint, exact hosted CI and independent source review. Explicit invocation preserves ordinary test collection.

The earlier reviewed C59 source and issue acceptance boundaries are unchanged for this re-review. This verdict covers the design and plan bytes. Source implementation review, hosted validation, delivery, and the separately authorized #72 publication and qualification are distinct later steps.
