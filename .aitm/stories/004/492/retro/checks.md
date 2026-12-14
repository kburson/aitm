# Composed tree checks

Base 02c04f94a9739fb74776f48fa1b3de48e08f30dc and head 979e2f4ace760a355fff89dbdff94b6c66c71dd9. [Final trusted verification](reverified.json). Native admission clear.

[First Core attempt](https://github.com/kburson/aitm/actions/runs/49294149205/attempts/1) lost the Darwin job before any step due to hosted ARM64 capacity. The aggregate correctly failed. The [targeted retry](https://github.com/kburson/aitm/actions/runs/49294149205/attempts/2) passed macOS and the same-artifact matrix.

- [python-base](https://github.com/kburson/aitm/actions/runs/49294149154/job/151668978413) SUCCESS 2026-12-14T13:13:02Z
- [Core test plan](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681489410) SUCCESS 2026-12-14T13:12:04Z
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49294149087/job/151668978522) SUCCESS 2026-12-14T13:12:05Z
- [tia](https://github.com/kburson/aitm/actions/runs/49294149397/job/151668978320) SUCCESS 2026-12-14T13:12:10Z
- [viewer](https://github.com/kburson/aitm/actions/runs/49294148966/job/151668976254) SUCCESS 2026-12-14T13:12:28Z
- [Measure core coverage](https://github.com/kburson/aitm/actions/runs/49294148856/job/151668976490) SUCCESS 2026-12-14T13:13:40Z
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49294148905/job/151668976248) SUCCESS 2026-12-14T13:12:02Z
- [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/49294148856/job/151668976025) SUCCESS 2026-12-14T13:13:13Z
- [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/49294148856/job/151668976704) SUCCESS 2026-12-14T13:14:03Z
- [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/49294149087/job/151669199260) SKIPPED 2026-12-14T13:12:05Z
- [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/49294148905/job/151668978691) SKIPPED 2026-12-14T13:11:45Z
- [python](https://github.com/kburson/aitm/actions/runs/49294149154/job/151668979216) SUCCESS 2026-12-14T13:14:50Z
- [Core wheel artifact](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681585803) SUCCESS 2026-12-14T13:11:57Z
- [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/49294148856/job/151668976398) SUCCESS 2026-12-14T13:12:20Z
- [Collect full test inventory (darwin)](https://github.com/kburson/aitm/actions/runs/49294148856/job/151668977889) SUCCESS 2026-12-14T13:12:29Z
- [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/49294148856/job/151670491376) SKIPPED 2026-12-14T13:14:03Z
- [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/49294148905/job/151668980511) SKIPPED 2026-12-14T13:11:45Z
- [quality](https://github.com/kburson/aitm/actions/runs/49294149154/job/151668978750) SUCCESS 2026-12-14T13:12:13Z
- [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681491586) SUCCESS 2026-12-14T13:13:06Z
- [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681493075) SUCCESS 2026-12-14T13:19:25Z
- [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681491400) SUCCESS 2026-12-14T13:20:16Z
- [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681492086) SUCCESS 2026-12-14T13:23:44Z
- [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681491421) SUCCESS 2026-12-14T13:18:22Z
- [file-checks](https://github.com/kburson/aitm/actions/runs/49294149154/job/151668978737) SUCCESS 2026-12-14T13:12:18Z
- [Core Linux containment](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681491690) SUCCESS 2026-12-14T13:12:35Z
- [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49294148856/job/151670488064) SUCCESS 2026-12-14T13:14:14Z
- [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/49294148856/job/151670491587) SKIPPED 2026-12-14T13:14:03Z
- [collect-evidence](https://github.com/kburson/aitm/actions/runs/49294149154/job/151671011724) SUCCESS 2026-12-14T13:15:07Z
- [Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681491716) SUCCESS 2026-12-14T13:29:56Z
- [Core installed wheel (darwin)](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681487930) SUCCESS 2026-12-14T14:30:21Z
- [aitm-ci](https://github.com/kburson/aitm/actions/runs/49294149154/job/151671194317) SUCCESS 2026-12-14T13:15:29Z
- [Core Python](https://github.com/kburson/aitm/actions/runs/49294149205/job/151681494423) SUCCESS 2026-12-14T13:24:05Z
- [Core wheel qualification](https://github.com/kburson/aitm/actions/runs/49294149205/job/151723462620) SUCCESS 2026-12-14T14:30:38Z

## Landing

Ordinary merge [ada55aa2](https://github.com/kburson/aitm/commit/ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21) at 2026-12-14T14:39:27Z. Remote ancestry, both ordered parents and exact reviewed tree verified. The [private publication receipt](release.json) binds the independent wheel, base Core, candidate, merge and tree. The local release digest and installed version were read back. The [trunk TIA run](https://github.com/kburson/aitm/actions/runs/49311573967) reproduced the same SHA256. No native sweep selector is modified.

[Trunk CI](https://github.com/kburson/aitm/actions/runs/49311574088) and [Viewer](https://github.com/kburson/aitm/actions/runs/49311574425) passed after merge. A second clean environment installed the published private wheel, verified dependencies, discovered the selector through Core and passed all 39 unit tests and nine receipt comparisons. GitHub shows all five records Delivered with cleared Blocked-By fields.
