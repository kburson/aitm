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

The fresh complete run from the candidate wheel passed 4,465 tests in 4,047.20 s with one skip at tests/integration/test_c37.py:105 requiring actual Linux namespaces. This includes the two registration variants and the 57-route CLI surface. Hosted Linux containment passed.

## Hosted checks on the reviewed candidate

- [python-base](https://github.com/kburson/aitm/actions/runs/49400725230/job/152049473865) SUCCESS 2026-12-14T21:47:24Z
- [Core test plan](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049474852) SUCCESS 2026-12-14T21:46:11Z
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49400725360/job/152049474615) SUCCESS 2026-12-14T21:46:07Z
- [tia](https://github.com/kburson/aitm/actions/runs/49400725427/job/152049473665) SUCCESS 2026-12-14T21:46:11Z
- [viewer](https://github.com/kburson/aitm/actions/runs/49400725364/job/152049473133) SUCCESS 2026-12-14T21:46:38Z
- [Measure core coverage](https://github.com/kburson/aitm/actions/runs/49400725292/job/152049474289) SUCCESS 2026-12-14T21:47:32Z
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49400725524/job/152049474191) SUCCESS 2026-12-14T21:46:03Z
- [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/49400725292/job/152049475272) SUCCESS 2026-12-14T21:47:16Z
- [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/49400725292/job/152049474307) SUCCESS 2026-12-14T21:49:10Z
- [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/49400725360/job/152049703903) SKIPPED 2026-12-14T21:46:07Z
- [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/49400725524/job/152049478102) SKIPPED 2026-12-14T21:45:48Z
- [python](https://github.com/kburson/aitm/actions/runs/49400725230/job/152049474433) SUCCESS 2026-12-14T21:48:24Z
- [Core wheel artifact](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049474238) SUCCESS 2026-12-14T21:46:02Z
- [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/49400725292/job/152049474225) SUCCESS 2026-12-14T21:46:19Z
- [Collect full test inventory (darwin)](https://github.com/kburson/aitm/actions/runs/49400725292/job/152049473566) SUCCESS 2026-12-14T21:56:26Z
- [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/49400725292/job/152051813286) SKIPPED 2026-12-14T21:49:10Z
- [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/49400725524/job/152049477067) SKIPPED 2026-12-14T21:45:48Z
- [quality](https://github.com/kburson/aitm/actions/runs/49400725230/job/152049474512) SUCCESS 2026-12-14T21:46:16Z
- [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049740862) SUCCESS 2026-12-14T21:47:15Z
- [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049741157) SUCCESS 2026-12-14T21:55:09Z
- [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049740810) SUCCESS 2026-12-14T21:54:58Z
- [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049740761) SUCCESS 2026-12-14T21:53:23Z
- [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049740759) SUCCESS 2026-12-14T21:52:34Z
- [file-checks](https://github.com/kburson/aitm/actions/runs/49400725230/job/152049474365) SUCCESS 2026-12-14T21:46:17Z
- [Core Linux containment](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049740555) SUCCESS 2026-12-14T21:47:05Z
- [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49400725292/job/152056822667) SUCCESS 2026-12-14T21:56:44Z
- [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/49400725292/job/152051813751) SKIPPED 2026-12-14T21:49:10Z
- [collect-evidence](https://github.com/kburson/aitm/actions/runs/49400725230/job/152051288062) SUCCESS 2026-12-14T21:48:44Z
- [Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049640236) SUCCESS 2026-12-14T22:02:20Z
- [Core installed wheel (darwin)](https://github.com/kburson/aitm/actions/runs/49400725442/job/152049640324) SUCCESS 2026-12-14T22:30:45Z
- [aitm-ci](https://github.com/kburson/aitm/actions/runs/49400725230/job/152051518817) SUCCESS 2026-12-14T21:49:05Z
- [Core Python](https://github.com/kburson/aitm/actions/runs/49400725442/job/152055929395) SUCCESS 2026-12-14T21:55:36Z
- [Core wheel qualification](https://github.com/kburson/aitm/actions/runs/49400725442/job/152080137683) SUCCESS 2026-12-14T22:30:56Z

## Paired follow-up

After qualification, [repeat](paired.py) in a scratch folder containing [installed.json](installed.json). Compare the two installs with interleaved order in 20 pairs per route after warmup. Both must reproduce the original digest. [Raw ns in execution order per pair](paired.json). This follow-up supplements the original decision without replacing any score.

| Command | Trunk median ms | Candidate median ms | Reduction | Candidate faster out of 20 |
| --- | ---: | ---: | ---: | ---: |
| backlog/show | 523.5 | 428.0 | 18.2% | 19 |
| backlog/list | 520.6 | 422.9 | 18.8% | 20 |
| backlog/explain | 853.1 | 625.5 | 26.7% | 20 |
| development/explain | 1412.3 | 968.2 | 31.4% | 20 |
