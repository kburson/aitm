# Installed read delivery checks

[PR #1174](https://github.com/kburson/aitm/pull/1174) from codex/1146-installed-reads at 91782987f2a95c1be5615b7453f9c294a8a3fe85 onto trunk ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21. Candidate tree dcd74b9c511acefffe08f086451c26ff9743c60e. No open GitHub blockers or native hold, infrastructure or queue flags at pickup.

Eight isolated regression cases failed before implementation. The focused 111 cases passed after implementation. Broader tests exposed the lost injectable registration guard in test_c45_registration_guard.py. Restored that entry point with a lazy delegate, then passed 23 focused checks, 4,346 Core unit tests and Ruff check and formatting.

Installed the fresh non-editable wheel with SHA256 c6b56e59c7a10474cb1c1b7c64245086be09db80a7c2a8847a3fc4e486708d77 into a private locked environment. Dependency check passed. Exit, stderr and normalized output matched installed trunk for show help, invalid and missing IDs, explicit refresh, missing planning anchor, invalid code ref, symbolic planning ref, corrupt SQLite and missing SQLite. Disposable fixtures only. [Scorer](score.py) uses the [original fixtures and control](../plan/2026-12-14-git-timing/method.md) with the delivery wheel in D/candidate.
