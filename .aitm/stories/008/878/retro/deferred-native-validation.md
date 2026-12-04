# Deferred native validation request

| Field | Recorded value |
| --- | --- |
| Request | 878/881/2026-12-04T23:41Z |
| Story and PR | [#878](https://github.com/kburson/aitm/issues/878) and [#881](https://github.com/kburson/aitm/pull/881) |
| Landed trunk commit | `8c8dd31e391f073407c46b5ba540c91cdadc90f3` |
| Registration UTC | 2026-12-04T05:45:50Z |
| Scheduled slot UTC | 2026-12-04 23:41 UTC |
| State | scheduled — deferred |
| Triage | kburson |

[Native platform sweep](https://github.com/kburson/aitm/actions/workflows/native-platform-sweep.yml)
covers the macOS filesystem selectors (native ACL and FSEvents,
atomic publication and watch) and the Windows installed wheel,
canonical bytes, native NTFS tests, and calibrated Git observation.
The [workflows](https://github.com/kburson/aitm/tree/8c8dd31e391f073407c46b5ba540c91cdadc90f3/.github/workflows)
give the exact commands.

Append the authenticated run and attempt when registered. If the
scheduled run selects newer trunk, verify ancestry of the landed
commit and coverage of the affected checks. The schedule registration
serves ordinary delivery. Qualification claims require executed evidence.

## First reconciliation

[Machine-readable request](native-validation/30698d84767abf1026874a73ddc79875c9fa5cc123ceaa43d3f14b00dac9aa00/request.json) ·
[Observation](native-validation/30698d84767abf1026874a73ddc79875c9fa5cc123ceaa43d3f14b00dac9aa00/run-47279600684-1-a52be7cb006ed1b617d33e4ad6d43a06063a57e88025c67a62af0267972efe0b.json).

[Run 47279600684, attempt 1](https://github.com/kburson/aitm/actions/runs/47279600684/attempts/1)
tested a descendant of the landed SHA. The calibrated Windows observer
passed. The routine macOS filesystem, Windows canonical wheel and Windows
NTFS checks were skipped in this C04 qualification dispatch. These checks
remain pending in the original batch. No native test failure was verified.

[Digest-verified Windows observer artifact observation](native-validation/30698d84767abf1026874a73ddc79875c9fa5cc123ceaa43d3f14b00dac9aa00/run-47279600684-1-7ca853ec897b789941cc35febf57b9842f7aa5b1569ccdc2bcd90cfbe3fc8fe9.json).
