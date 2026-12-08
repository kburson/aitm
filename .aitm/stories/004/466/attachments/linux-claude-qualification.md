# Claude Code ordinary CLI turns on Linux (#466)

Live qualification of the session-owned accounting path for supervised ordinary Claude Code print turns on one Linux host. Pilot `tools/qualification/claude_cli_pilot.py` from [PR 1058](https://github.com/kburson/aitm/pull/1058). The capture ran at `93092f7`, and the approved head `28b34c7` recovered the same store.

| Field | Value |
| --- | --- |
| Host | Ubuntu 24.04.5 LTS, aarch64, disposable Docker Desktop 4.89.0 container on macOS |
| Harness | Claude Code 2.1.331, linux-arm64 npm build, `claude.exe` SHA-256 `3e5afea76cf6ed53f42076d8b175c4ee3d9ab34cd9b90452da115d21ad0d5d31` |
| Sign-in | Claude.ai sign-in made inside the container; launch environment HOME, USER, PATH only |
| Route | headless print, fresh `--session-id` then `--resume` in one native session; model claude-sonnet-5-5 |
| Runtime | Python 3.13.18 |

| Turn | Requests | Input | Cached input | Cache write 1h | Cache write 5m | Output | Thinking | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fresh | 2 | 33,230 | 33,226 | 14,405 | 0 | 61 | 0 | 47,696 |
| resume | 2 | 47,739 | 47,733 | 104 | 0 | 61 | 0 | 47,904 |

- Both receipts are complete, completed, revision 1, and attributed to story 466 at dispatch. Story total: 95,600 tokens.
- Every counter and every per-request rate input equals an independent tally of the retained transcript, bound to each attempt's own native prompt.
- After switching the active story to 467, a fresh-process recovery reproduced both settled revisions exactly, with unchanged rate evidence and no conflicts. The local receipt set stayed byte-identical (`ddec4013533a9b14ff7b61ff63b36336b35bb744174893013e997f6604494172`) on story 466.
- Independent review: Codex gpt-6.2-sol (high), four rounds, approved at `28b34c7`.
- Raw transcripts and credentials stayed private in the container.

## Supported route

| Provider on Linux | Qualified live path | Coverage limits |
| --- | --- | --- |
| Claude Code 2.1.331 (linux-arm64) | Fresh and resumed headless print capture, exact retained recovery after a story switch | Proved on Ubuntu 24.04 aarch64 in Docker only. Linux x64, other distributions, the interactive `cli` route and Agent children on Linux remain fixture-only. A refused sign-in fails at launch with no receipt. |
