# Platform-specific tests and CI placement

Audit source `36194e35b24eb494455b5e4cd08528e736dc08d8`. This audit used local
collection on Darwin and Linux, source review, and existing Windows and
macOS Actions receipts. It launched no hosted macOS or Windows jobs.

## Inventory

| Collected profile | Linux | Darwin | Unique IDs |
| --- | ---: | ---: | ---: |
| Core product | 1,920 | 1,920 | 1,920 |
| Core tooling | 49 | 49 | 49 |
| Usage product | 2,334 | 2,328 | 2,336 |
| CI tools | 981 | 981 | 981 |
| Board tools | 43 | 43 | 43 |
| Dashboard tools | 61 | 61 | 61 |
| Darwin native directory | 15 | 15 | 15 |
| Windows native directory | 2 | 2 | 2 |
| **Unique** | **5,405** | **5,399** | **5,407** |

Collection counts include skipped cases. The 15 Darwin directory cases
skip on Linux. Windows files can be collected on a non-Windows host.
Native NTFS execution is established by the existing Windows receipt.

| Physical host | Product cases exclusive to that host | Separate native calibration cases |
| --- | ---: | ---: |
| Linux | 6: Core Bubblewrap, 3 native inotify, 1 ACL and 1 live procfs | 2: process observation and real containment calibration |
| macOS | 16: Core sandbox-exec, 3 ACL and 12 FSEvents | 1: Endpoint Security |
| Windows | 2: exact NTFS path and byte handling, installed wheel build and reopen | 1: Windows process observation |
| **Total** | **24** | **4** |

The two Darwin-only errno parameter IDs and four Linux-only fake
parameter IDs do not require the host kernel. The 36 focused observer
tests contain synthetic cases that are portable. Some shared nodes
carry distinct platform assertions. Those are separate from the
exclusive count.

## Job placement

The signed build, Core shards, real Linux containment and portable
installed-wheel job already run on Ubuntu 24.04. Xcode lookup appears
only in the independent Darwin observer. Linux CI should remain the
ordinary PR and trunk gate. Keep the two 92% unit floors and the Core
integration ceiling.

The scheduled category catalog contains 3,436 IDs. The hosted allocator
sends 3,419 to Linux, 15 native cases to the Darwin systems job and two
mocked errno cases to a second Darwin job. Make the mocked errno tests
host independent and run them on Linux. Move the native Darwin work to
one affected-change or release-qualification lane so the Linux sweep
does not wait for an Apple runner.

The existing native macOS job ran 46 cases in 1.66 seconds after
allocation. Start by batching and changing triggers, retaining the
existing assertions. Target eight Usage cases in the steady state:
three ACL cases, real FSEvents delivery and teardown, directory-only
observation without payload reads, one representative dropped-event
reconciliation, native file no-replace, and native directory exchange.
Keep all flag mappings and failure decisions in the Linux fake suite.
The distinct native start/teardown diagnostics remain available for
affected work.

| macOS feature changed | Add to the same hosted job, when applicable |
| --- | --- |
| Core sandbox | C36, the actual sandbox-exec descendant proof |
| Core process cleanup | Two orphaned-leader cases for finish and abandon using Darwin libproc |
| Usage process identity or IPC | One Darwin libproc or one getpeereid case for the affected boundary |
| TIA path identity | The real APFS normalization alias assertion |
| Darwin process observation | Endpoint Security calibration and a positive Git witness, on demand |

Live Desktop callbacks need an app-enabled host. Keep those checks
separate from GitHub-hosted filesystem jobs.

For Windows, retain one targeted installed-wheel job with the two NTFS
cases. The current job has six unique pytest IDs and eight executions,
including the same two NTFS cases a second time under the observer. If
a Git-accounting receipt is required, run those two cases through the
observer once with its calibration. The existing policy also promises
Windows rate-card and Core export byte evidence. Keep those targeted
shared checks until an explicit equivalence review establishes that
another witness preserves their platform-specific assertions.

The audit changes no delivery gate. #877 tracks the manual-only Darwin
observer trigger. The Xcode-specific budget proposals #874–#876 are
deferred while the Linux-first qualification scope is reconciled.
The prior exact 161/100 matrix remains a failed qualification result
under the accepted C04 scope. Any smaller required host roster needs
an explicit reviewed qualification change before closing #694.

## Evidence

- [Signed Ubuntu CI](https://github.com/kburson/aitm/blob/36194e35b24eb494455b5e4cd08528e736dc08d8/.github/workflows/ci.yml)
- [Core Linux CI](https://github.com/kburson/aitm/blob/36194e35b24eb494455b5e4cd08528e736dc08d8/.github/workflows/core-ci.yml)
- [Scheduled category sweep](https://github.com/kburson/aitm/actions/runs/47214475019)
- [Usage native macOS receipt](https://github.com/kburson/aitm/actions/runs/47123677281)
- [Exact-trunk Darwin observer receipt](https://github.com/kburson/aitm/actions/runs/47256721799)
- [Windows wheel and NTFS receipt](https://github.com/kburson/aitm/actions/runs/47255858063)
- [Platform requirements](https://github.com/kburson/aitm/blob/36194e35b24eb494455b5e4cd08528e736dc08d8/docs/platform-requirements.md)

## Exact minimum selectors

The eight proposed Usage macOS cases collect on the local macOS host
with no collection-time skip. Paths are relative to `packages/aitm-usage`.

- `native-tests/test_darwin_acl.py` selects the three exact ACL cases.
- `native-tests/test_darwin_watch.py::test_darwin_drop_wrap_and_mount_flags_reconcile[4]`
  selects one native dropped-event recovery.
- `tests/test_host_watch.py::test_native_watch_reports_change_and_retires_resources`
  checks real event delivery and teardown.
- `tests/test_host_watch.py::test_native_watch_opens_directories_and_no_payloads`
  checks the directory-only observation boundary.
- `tests/test_host_fs_publication.py::test_existing_destination_survives_noreplace[file]`
  exercises actual native no-replace and verifies exact retained bytes.
- `tests/test_host_fs_publication.py::test_native_directory_exchange_preserves_exact_entries`
  exercises actual atomic exchange and retained identity.

On Windows, `windows-tests/test_effort_ntfs.py` contains
`test_ntfs_reads_exact_inputs_and_refuses_native_custody` and
`test_ntfs_installed_report_writes_exact_redirected_bytes`. Keep exact
installed wheel preparation. Linux continues to own the portable suite.
