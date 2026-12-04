# Exact native qualification request

| Field | Evidence |
| --- | --- |
| Stories and PR | [#694](https://github.com/kburson/aitm/issues/694), [#885](https://github.com/kburson/aitm/issues/885), [#886](https://github.com/kburson/aitm/pull/886) |
| Exact landed commit | `4ecdc3de89e6bd3513c6f03508ea1abcca3490e3` |
| Exact tree | `225ba1fc5a23af2cf92abc92412dcb0e31fd3c21` |
| Workflow native run | [47279600684 attempt 1](https://github.com/kburson/aitm/actions/runs/47279600684/attempts/1) |
| Dispatch registration UTC | 2026-12-04T06:13:02Z |
| Mode | C04 qualification on trunk |
| Native required witnesses | macOS G02, G03 private fetch, G06, R02 and Windows installed NTFS |
| State at registration | Both native jobs queued. Trunk guard passed. Regular macOS job skipped. |
| Triage | kburson |

The [exact Linux qualification receipts](../../../006/694/plan/approved-roster-linux-4ecdc3de.md)
record 66 named starts and zero across 4,901 workflow tests. The
[exact trunk CI run](https://github.com/kburson/aitm/actions/runs/47278810056/attempts/2)
passed on attempt 2. Attempt 1 failed an unchanged Usage journal fixture,
and isolated Linux repetition passed three times before the exact rerun.

The workflow and its trusted verifier passed delivery review before
merge. C04 stays open pending authenticated native results and an
accepted combined total. The deferred required run can remain in its
queue while independent work proceeds.
