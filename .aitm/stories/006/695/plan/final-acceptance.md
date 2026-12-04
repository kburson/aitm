# Final C05 integration reconciliation

The exact landed source is `a073509eabd9f0c28ee2348daea302d6f3e45832`, tree `7b54b6890597cef0d2321c7d2bd37642e45b12ef`. The
temporary legacy bypass key is removed. Filesystem, Git and process entry
points retain scoped adapter and approved runner permissions under the
candidate guard. The 242 original fingerprints comprised 93 Git, 139
filesystem and 10 process fingerprints. All ownership dispositions are
linked in the [audit history](audit-progress.md).

| Hosted Linux suite | Unit | Integration | Unit share | Outcomes |
| --- | ---: | ---: | ---: | --- |
| Core | 1,949 | 29 | 98.53% | Integration 28 passed, one expected host skip |
| Usage | 2,211 | 143 | 93.93% | Matched Linux suite passed |

Both suites cleared the 92% unit requirement. The Core integration share
is 1.47% against the limit of less than
8%. All 29 integration timing keys match the stable collected IDs and the
outcome-bearing authenticated Core artifact. The committed scheduling
weights record their own source, runner, runtime, Git version and run attempt.
The one expected off-host skip is retained in the sample, with a positive
scheduler placeholder in the timing table.

[Matched Linux evidence](final-matched-linux.json) ·
[Candidate signed CI](https://github.com/kburson/aitm/actions/runs/47339560611) ·
[Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47340336344) ·
[Exact landed Linux process proof](final-linux-git-proof.md) ·
[Platform selection delta](platform-selection-delta.md) ·
[Prerequisite readback](prerequisites-verified.md)

The Linux process proof checks all 11 approved Linux witnesses and zero
workflow Git process starts, including setup and teardown. The original
[C04 cross-platform budget](../../694/retro/delivery.md) retains its
same-source Linux, macOS and Windows receipts. Routine native checks on
macOS and Windows use the isolated sweep and its separately linked
scheduled receipt. Open support limits remain with [C06](https://github.com/kburson/aitm/issues/696).
