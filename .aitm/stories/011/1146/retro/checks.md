# Installed read delivery checks

[PR #1174](https://github.com/kburson/aitm/pull/1174) from codex/1146-installed-reads at 91782987f2a95c1be5615b7453f9c294a8a3fe85 onto trunk ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21. Candidate tree dcd74b9c511acefffe08f086451c26ff9743c60e. No open GitHub blockers or native hold, infrastructure or queue flags at pickup.

Eight isolated regression cases failed before implementation. The focused 111 cases passed after implementation. Broader tests exposed the lost injectable registration guard in test_c45_registration_guard.py. Restored that entry point with a lazy delegate, then passed 23 focused checks, 4,346 Core unit tests and Ruff check and formatting.

Installed the fresh non-editable wheel with SHA256 c6b56e59c7a10474cb1c1b7c64245086be09db80a7c2a8847a3fc4e486708d77 into a private locked environment. Dependency check passed. Exit, stderr and normalized output matched installed trunk for show help, invalid and missing IDs, explicit refresh, missing planning anchor, invalid code ref, symbolic planning ref, corrupt SQLite and missing SQLite. Disposable fixtures only. [Scorer](score.py) uses the [original fixtures and control](../plan/2026-12-14-git-timing/method.md) with the delivery wheel in D/candidate.

## Acceptance

The [80 scored results](installed.json) used the [predeclared command targets and limits](../plan/2026-12-14-delivery.md). Each fresh process matched trunk after removing operation_id. Both explanation guard counts and the pinned index sources and trees were checked. All values below are ms except percent improvement over the earlier trunk median.

| Command | Target | Median | Median ceiling | Improvement | p95 | p95 limit | Max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| show | 370.738 | 435.399 | 453.616 | 4.0% | 469.042 | 534.578 | 552.221 |
| list | 373.524 | 434.627 | 459.799 | 5.5% | 460.924 | 692.524 | 471.887 |
| backlog explain | 548.261 | 638.662 | 739.185 | 13.6% | 706.585 | 821.222 | 730.958 |
| bound dev explain | 838.331 | 993.067 | 1221.167 | 18.7% | 1072.647 | 1372.109 | 1207.977 |

All four commands passed the binding median and p95 requirements. All four missed the aspirational prototype medians in this run. One show sample exceeded its p95 line. No sample was removed. Absolute improvements refer to the original spike and may include host variation.

The initial editable suite was interrupted after 4,408 passes, one skip and three failures. Both test_explain_uses_pinned_policy_admission_without_refresh variants exercised the guard injection fixed above. test_cli_surface explicitly requires a non-editable catalog. The second full run uses the installed candidate.

[Independent review](reviews.md) · [Initial trusted verification](initial.json)
