# C43 first hosted qualification hold

[Draft PR #617](https://github.com/kburson/aitm/pull/617) stayed open and draft. Project 24 read #50 in Dev.

| Candidate identity | Value |
| --- | --- |
| Base and first parent | `1d2d69dc1eaae804dc644dbe57bd06571221fa49` |
| Source head and second parent | `493091567287be496f97dc9d51fe695961b50638` |
| Synthetic merge | `e085f7a4b9383e534181e8149589d0b487b833d3` |
| Tree | `27b4ef4b583252ab132152327582a3d89085087c` |

[Repository CI 46349158506](https://github.com/kburson/aitm/actions/runs/46349158506/attempts/1) passed. The trusted exact-base verifier reported a repository pass at `2026-11-30T03:52:38.756386+00:00`. [Core CI 46349158433](https://github.com/kburson/aitm/actions/runs/46349158433/attempts/1) reported failure. The run began at `2026-11-30T03:46:34Z` and GitHub recorded its completion update at `2026-11-30T03:53:52Z`.

All eight failures reported `UnknownTree` at the same fixture boundary. The closeout test needed a configured workflow digest. The fixture attempted to read a code object before the preflight that fetches it in shared-topology tests. The affected tests exercise C32 admission, C33 capture, C34 provisioning, C35 execution, C37 containment, C38 review, #608 recovery, and C95 selection. Core reported 1,392 passed and one skipped alongside those eight failures. The candidate had no readiness or source-review attempt.

Both Linux full unique collections satisfied the numeric gates. Core reported 1,294 unit, 107 integration, 1,401 total and (10,700 < 11,208). Usage reported 1,644 unit, 142 integration, 1,786 total and (14,200 < 14,288).

The corrected candidate takes the explicit workflow fixture bytes and restores the fetch before the code-tree read. Empty action scans avoid an extra shared-policy refresh. The draft source advanced to `1b5f14086f4fb4ad1dcd430d437c6eb654a3512f` with tree `946bfbdaf8c945c3ad5531e3de465631f8035ea0`. Its new [repository run](https://github.com/kburson/aitm/actions/runs/46350032189) and [Core run](https://github.com/kburson/aitm/actions/runs/46350032200) began at `2026-11-30T03:55:29Z`. This receipt records an observed qualification hold and no runtime transition or implementation clock.
