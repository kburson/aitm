# Integration and adapter audit progress

Guard comparison from the initial rollout at `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `abea3b3bfd2ea622a0c00f4e7ab3e0c1011d9ee6`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 93 | 76 |
| gh | 16 | 0 | 16 |
| http | 2 | 0 | 2 |
| filesystem | 453 | 139 | 314 |
| sqlite | 9 | 0 | 9 |
| process | 48 | 10 | 38 |
| **Total** | **697** | **242** | **455** |

The remaining fingerprints span 70 tracked files. Static entries include repeated calls and conservative matches. Use exact source ownership to decide which entries require adapter migration. Use observed executions to establish the runtime budget.

| Largest remaining source groups | Legacy fingerprints |
| --- | ---: |
| `tools/ci/category_sweep.py` | 21 |
| `tools/ci/ci_fast_story_shadow.py` | 12 |
| `tools/qualification/isolated_grok_pilot.py` | 12 |
| `packages/aitm-usage/src/aitm_usage/_monitor_journal_store.py` | 8 |
| `packages/aitm-core/src/aitm_core/store/workspace.py` | 7 |
| `packages/aitm-usage/src/aitm_usage/_isolated_qualification.py` | 7 |
| `tools/ci/product_shards.py` | 7 |
| `packages/aitm-core/src/aitm_core/delivery/trees.py` | 6 |
| `packages/aitm-core/src/aitm_core/setup/init.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/publication.py` | 6 |
| `packages/aitm-core/src/aitm_core/store/validation.py` | 6 |
| `packages/aitm-usage/src/aitm_usage/monitor_control.py` | 6 |

The tracked legacy GitHub CLI and HTTP categories are empty. Continue against the [Core Git](core-git-residual-triage.md), [Usage storage](usage-residual-triage.md) and [CI tooling](tooling-residual-triage.md) source triage to distinguish confirmed direct callers from operations already owned by native adapters. The [exact CI incident](ci-incident-test-disposition.md) and [CI tooling test dispositions](tooling-test-dispositions.md) identify which assertions require native runtimes and which belong to fake-backed policy tests. [External interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces)

The exact signed #860 candidate observed 1,891 Core unit and 29 Core integration tests on Linux, or 1.51% integration. Usage observed 2,195 unit and 140 integration tests. Both 92% unit floors and the strict Core integration share remain in force. Final matched C05 verification and duration refresh are pending. [Core lane plan](https://github.com/kburson/aitm/actions/runs/47126634812/job/144324724467) · [Usage floor](https://github.com/kburson/aitm/actions/runs/47126635174/job/144324940426)

The exact-base guard passed at `0dd69077c7d9da3914bbf8e597e9d58dda757e9a` with the same 242 allowed legacy fingerprints. [Bootstrap ref creation #861](https://github.com/kburson/aitm/issues/861) owns the confirmed raw compare-and-create in Core setup.

PR #862 delivered #861 on exact trunk `aff40ab793dc529d40419fa0d5c08b85fb60c78c`. The policy retains 241 legacy fingerprints, comprising 92 Git, 139 filesystem and 10 process entries. [Delivery sign-off](../../../008/861/retro/delivery.md)

[Category worker supervision #865](https://github.com/kburson/aitm/issues/865) owns a confirmed direct process launch.

PR #867 delivered #865 on exact trunk `a73eb7758d2e8a65b5a717af5d4f338e03a37e0d`. The policy retains 240 legacy fingerprints: 92 Git, 139 filesystem and nine process entries. The selected worker runtime owns the retired launch. The exact Linux candidate preserved both 92% unit floors and a 1.51% Core integration share. [Delivery sign-off](../../../008/865/retro/delivery.md)

PR #873 delivered #870 on exact trunk `d63b2cd7e9db03e0b7a940de586e2863587433ff`. The policy retains 238 legacy fingerprints, with 90 Git, 139 filesystem and nine process entries. [Delivery sign-off](../../../008/870/retro/delivery.md)

PR #872 delivered #871 on exact trunk `2d2b038d0cdc889bd267c3471e8eea9943c00438`. The policy retains 237 legacy fingerprints, with 90 Git, 138 filesystem and nine process entries. [Delivery sign-off](../../../008/871/retro/delivery.md)

Exact trunk `2d2b038d0cdc889bd267c3471e8eea9943c00438` remains the
237-entry audit baseline after #871. [Workspace Git ownership #880](https://github.com/kburson/aitm/issues/880)
targets three confirmed raw Git fingerprints. Its local Linux candidate
observed 1,919 Core passes and two host-dependent skips. The candidate
has no delivery PR while the old Darwin observer trigger can react to
the Git adapter path. [Trigger cutover #877](https://github.com/kburson/aitm/issues/877)
removes that launch path.

[Exact Linux budget refresh](../../694/plan/trunk-2d2b038d-linux-receipts.md)
measured zero workflow Git starts across 4,899 tests. The signed #881
candidate matched the prior Core roster at 1,891 unit and 29 integration
tests (1.51% integration). C05 still needs final matched suite receipts,
ownership and baseline retirement, and C04 closure.


PR #883 delivered #880 on exact trunk
`e380685432f61848e1a0691d2e3443f2a7e49633`. The policy retains
234 legacy rows: 87 Git, 138 filesystem, and nine process. The exact
signed candidate observed 1,892 Core unit and 29 Core integration
nodes (1.51% integration). [Exact Core CI](https://github.com/kburson/aitm/actions/runs/47277180941) ·
[Delivery sign-off](../../../008/880/retro/delivery.md)

[Workspace branch claim follow-up #884](https://github.com/kburson/aitm/issues/884)
owns the verified validation, object kind, and atomic ref mutation bypasses.

PR #887 delivered #884 at exact trunk `9fc8e73fdeea22e95bd91053866afd99f5c5dfd4`. The guard retains 231 legacy rows: 84 Git, 138 filesystem and nine process. [Delivery sign-off](../../../008/884/retro/delivery.md).

The [required C04 matrix](../../694/retro/delivery.md) passed and #694 is Done. #695 still requires ownership disposition and matched final evidence. [Publication blobs #888](https://github.com/kburson/aitm/issues/888) owns three confirmed direct Git rows.

PR #889 delivered #888 at exact trunk
`fe6e9f416c7cf6d026995a9c27ae59901e1d81a5`, leaving 228 legacy rows:
81 Git, 138 filesystem and nine process.
[Delivery sign-off](../../../008/888/retro/delivery.md). #890 owns six
literal ref validation rows and #892 owns two selected descriptor reads.

PR #891 delivered #890 at exact trunk
`453efa5c8ba4d2d130a8e12e44032b618231c4ab`. The guard retains
222 legacy rows: 75 Git, 138 filesystem and nine process.
[Delivery and measured G02](../../../008/890/retro/delivery.md).
[#894](https://github.com/kburson/aitm/issues/894) adjudicates six
already-owned tooling and runner rows under exact guard permissions.

PR #893 delivered #892 on exact trunk
`dca8d23949a2ac25d6c0019ef922a8021ac1cba0`. The guard retains 220
legacy rows: 75 Git, 136 filesystem and nine process.
[Delivery sign-off](../../../008/892/retro/delivery.md).

The matched promoted tree `27be0c60b63429d23b94db2de1230db3ed0c286c`
has 1,894 Core unit and 29 integration collection IDs, and 2,195
Usage unit and 140 integration IDs. Both above-92% unit floors and
the strict Core integration share of 1.51% pass. All 29 Core integration
IDs join to a measured XML duration and phase outcome. The known macOS
containment case was skipped on Linux. This is a matched checkpoint,
with final C05 evidence remaining after residual migration.
[Matched timing and roster](core-linux-duration-sample-893.json).

PR #895 delivered #894 on exact trunk
`34980438a0ea0ddac69071d06f3b29901ad95bda`. Exact runner and selected
PlanningGit proof retired five Git rows and one process row. The
legacy baseline is **214** rows, with 70 Git, 136 filesystem and eight
process rows. This was guard ownership reconciliation with identical
operational calls. [Delivery sign-off](../../../008/894/retro/delivery.md).

PR #897 delivered #896 at exact trunk
`92b34e84ab1e6f5c4141f98751cabedf453dbbf9`. Recovery fence enumeration
and synchronization now use the selected directory pin. The guard
retains **212** rows, with 70 Git, 134 filesystem and eight process
rows. [Delivery sign-off](../../../008/896/retro/delivery.md).
[#898](https://github.com/kburson/aitm/issues/898) owns the four exact
Core common-directory lookups.

PR #899 delivered #898 at exact trunk
`18b80fa105e9eb48c2cbe87e5c5192986b684fc2`. The guard retains **208**
rows, with 66 Git, 134 filesystem and eight process rows.
[Delivery sign-off](../../../008/898/retro/delivery.md).

At the promoted tree `3d03653ea199bc529b92c2856107e597713e4419`, the
authenticated Linux Core plan recorded 1,895 unit and 29 integration
nodes (1.51% integration). Matching signed Usage CI on Ubuntu 24.04
and Python 3.13.9 recorded 2,196 fast-unit, 94 local integration and 46
systems integration cases. All 2,336 Usage cases passed, and the
selected exact wheel smoke passed. The matching candidate Usage coverage
was 19,850/21,557 product statements and 1,258/1,343 helper statements.
Both unit floors hold at this checkpoint. [Core CI](https://github.com/kburson/aitm/actions/runs/47284364294)
and [signed Usage CI](https://github.com/kburson/aitm/actions/runs/47284364789).

[#900](https://github.com/kburson/aitm/issues/900) owns the fast-shadow
process row. [#902](https://github.com/kburson/aitm/issues/902) owns
three selected journal genesis filesystem rows.

PR #901 delivered #900 at exact trunk
`a5dc0d27bf5cc2d987b412953da40981b193833c`. A legacy fast-shadow
process launch now uses selected PytestRuntime. The guard retains
**207** rows, with 66 Git, 134 filesystem and seven process rows.
[Delivery sign-off](../../../009/900/retro/delivery.md).
[#904](https://github.com/kburson/aitm/issues/904) owns the journal
sidecar and parent durability slice separate from genesis #902.

PR #903 delivered #902 at exact trunk
`a87de1ca1716994e4b42f99a1aee97b78a569355`. The selected private
filesystem owns staged journal genesis. The guard retains **204**
rows, with 66 Git, 131 filesystem and seven process rows. Area totals
are 80 Core, 45 Usage and 79 tooling rows.
[Delivery sign-off](../../../009/902/retro/delivery.md).
[#906](https://github.com/kburson/aitm/issues/906) owns the Core
publication range and commit-subject calls.

PR #905 delivered #904 at exact trunk
`ad4469bb0b19180c54ecdc6d2f522680551b5730`. The selected private
filesystem now owns journal sidecar, directory and parent durability.
The guard retains **199** rows, made up of 66 Git, 126 filesystem and
seven process rows. [Delivery sign-off](../../../009/904/retro/delivery.md).

Matched Linux checkpoint on tree `8ee174f7443af77f9f496f12db3e62736ac822dc`:
1,895 Core unit and 29 integration IDs (1.51% integration), plus
2,197 Usage fast-unit, 94 local integration and 46 systems integration
cases, all 2,337 successful. Both at-least-92% unit floors held.
[Core CI](https://github.com/kburson/aitm/actions/runs/47286681988)
and [signed Usage CI](https://github.com/kburson/aitm/actions/runs/47286682013).
[#908](https://github.com/kburson/aitm/issues/908) owns the product
shard filesystem custody scope.

PR #907 delivered #906 at exact trunk
`e4672a3ab0ccdc5cfce85de2d76f4fe0ccdbdb5c`. Two exact history queries
now belong to the selected Core Repository. The guard retains **197**
rows, with 64 Git, 126 filesystem and seven process rows.
[Delivery sign-off](../../../009/906/retro/delivery.md).

The matched Linux checkpoint on tree
`a014d3ed21f5b50b577f29d403b33d1a2a5099a0` recorded 1,896 Core unit
and 29 integration IDs (1.51% integration), and 2,197 Usage unit and
140 integration IDs (all 2,337 passed). Both unit floors held.
All 29 Core integration IDs joined to their authenticated worker
reports and JUnit timings. Twenty-eight passed and the expected
macOS containment case skipped on Linux.
[Matched timing, roster and artifact digests](core-linux-duration-sample-907.json).

PR #909 delivered #908 at exact trunk
`bf731ee0637949dd44972b68d16b80cc9e0b3bdd`. Product shard filesystem
custody uses a named adapter. The guard retains **190** rows, with
64 Git, 119 filesystem and seven process rows.
[Delivery sign-off](../../../009/908/retro/delivery.md).
[#910](https://github.com/kburson/aitm/issues/910) owns four category
checkout Git/process rows.

PR #911 delivered #910 at exact trunk
`56fcaf31b7789650c3333ac50fd3cb66897ad791`. The selected category
checkout owns the native local clone and capture, with typed operations
at all three callers. The guard retains **186** rows, with 62 Git,
119 filesystem and five process rows.
[Delivery sign-off](../../../009/910/retro/delivery.md).
[#912](https://github.com/kburson/aitm/issues/912) owns pinned control
inbox custody. [#914](https://github.com/kburson/aitm/issues/914) owns
pytest observer receipt custody.

PR #913 delivered #912 at exact trunk
`663d080220b07393f155d223440708530c8817c6`. Selected filesystem owns
control inbox custody. The guard retains **181** rows, with 62 Git,
114 filesystem and five process rows.
[Delivery sign-off](../../../009/912/retro/delivery.md).

At the matching `c35879d17df4500e7171ed0d7b6eb7f163c3ed0c` tree, Linux
Core again recorded 1,896 unit and 29 integration cases (1.51%).
Usage recorded 2,197 unit and 140 integration, all 2,337 passed.
Both unit floors passed. Every Core integration ID joins to its exact
phase evidence and JUnit duration. Twenty-eight passed and the
expected macOS containment test skipped.
[Matched timings and artifact digests](core-linux-duration-sample-913.json).
[#916](https://github.com/kburson/aitm/issues/916) owns the category
worker seal custody follow-up.

PR #915 delivered #914 at exact trunk
`c2d4c6c161e8510668d0411d083b7f0ce05e184e`. The selected receipt
filesystem owns observer writes and exact worker evidence reads.
The guard retains **177** rows, with 62 Git, 110 filesystem and five
process rows. [Delivery sign-off](../../../009/914/retro/delivery.md).
[#918](https://github.com/kburson/aitm/issues/918) owns seven private
category scratch filesystem calls independently of seal custody #916.

PR #917 delivered #916 at exact trunk
`2307263452f99d5ee1579681a75bddb50e536336`. Category worker seal and
verification custody use a selected filesystem. The guard retains
**173** rows, with 62 Git, 106 filesystem and five process rows.
[Delivery sign-off](../../../009/916/retro/delivery.md).
The matching Linux suite passed both unit floors. All 29 Core
integration IDs matched measured outcomes and timings, with 28 passes
and one expected host skip. Usage passed all 2,337 cases.
[Matched results and archive digests](core-linux-duration-sample-917.json).
[#919](https://github.com/kburson/aitm/issues/919) owns category
local output custody. [#921](https://github.com/kburson/aitm/issues/921)
owns selected Core planning history validation.

PR #920 delivered #918 at exact trunk
`e261625d6fb1e654ace1f153a56892554752952a`. Category scratch and fixture
provisioning uses selected filesystem operations. The guard retains
**166** rows, with 62 Git, 99 filesystem and five process rows.
[Delivery sign-off](../../../009/918/retro/delivery.md).

PR #922 delivered #919 at exact trunk
`9b31aa459a361bed391607303f80405689a33f73`. Local category plan,
selection and result custody use the selected filesystem. The guard
retains **162** rows, with 62 Git, 95 filesystem and five process
rows. [Delivery sign-off](../../../009/919/retro/delivery.md).
[#924](https://github.com/kburson/aitm/issues/924) owns registry and
scope state snapshot readback and publication confirmation.

PR #923 delivered #921 at exact trunk
`9580ef73e67fc7ed2e0ad3a7bc58488e8e2b01ed`. Seven planning history
operations route through selected Core Repository. The guard retains
**156** rows, with 56 Git, 95 filesystem and five process rows.
[Delivery sign-off](../../../009/921/retro/delivery.md).

Matched Linux evidence on tree `ef4787cdd584f412b7a5df85bb3ef1fe4f16e17e`
recorded 1,897 Core unit and 29 integration IDs (1.51%), and 2,197
Usage unit and 140 integration IDs. Both 92% floors passed. All 2,337
Usage cases passed. All 29 Core integration cases have authenticated
outcomes and JUnit durations, with 28 passes and one expected host skip.
[Matched roster and timing](core-linux-duration-sample-923.json).

PR #925 delivered #924 at exact trunk
`fbc5b83197389f3651ad958f87e5aa30a48a7133`. Selected registry and
scope snapshot custody retires five filesystem rows. The guard
retains **151** rows, with 56 Git, 90 filesystem and five process
rows. [Delivery sign-off](../../../009/924/retro/delivery.md).

Current matched Linux evidence records 1,897 Core unit and 29
integration cases and 2,197 Usage unit and 140 integration. Both
92% unit floors and the 1.51% Core integration ratio pass. All 29 Core
integration timings match the observation and JUnit receipt. The
expected macOS-only containment case skipped. All 2,337 Usage
cases passed. [Matched timing and roster](core-linux-duration-sample-925.json).
[Remaining guard rows](guard-residuals-925.json) and
[exact ownership triage](next-slices-925.md) retain the still-open
implementation and final acceptance work.

PR #927 delivered #926 at exact trunk
`aab6973b3817d7306e9bf35ca6e35e08cedcef2c`. Selected Git ref custody
covers the retained publication ref and exact readback. The guard
retains **150** rows, with 55 Git, 90 filesystem and five process rows.
[Delivery sign-off](../../../009/926/retro/delivery.md).
[#928](https://github.com/kburson/aitm/issues/928) selects the five
CLI anchors. [#930](https://github.com/kburson/aitm/issues/930)
selects review identity-map input bytes and removes its staging copy.

PR #929 delivered #928 at exact trunk
`f403f90be3fed85b521cd946d564e99800d38b4b`. The selected state
filesystem owns the five installed CLI anchor reads. The guard
retains **145** rows, with 55 Git, 85 filesystem and five process
rows. [Delivery sign-off](../../../009/928/retro/delivery.md).

Matched Linux evidence records 1,904 Core unit and 29 integration
cases (1.50%), with 2,197 Usage unit and 140 integration cases.
All 2,337 Usage cases passed. Both unit floors passed. Exact archived
Core outcomes and timings join all 29 integration cases, with 28
passes and one expected host skip.
[Matched roster and timing](core-linux-duration-sample-929.json).
[#931](https://github.com/kburson/aitm/issues/931) owns the three
pinned subtree queries.

PR #932 delivered #930 at exact trunk
`fee18bad4529c863b5dfc99dd24c562bb3337b4d`. Selected filesystem
reads and reuses the input identity-map bytes. Guard retains **142**
rows, with 55 Git, 82 filesystem and five process rows.
[Delivery sign-off](../../../009/930/retro/delivery.md).
[#934](https://github.com/kburson/aitm/issues/934) owns the three
private wake scheduler descriptor operations.

PR #933 delivered #931 at exact trunk
`4d1ccf6fbe1d74d853281402db55924cd9fb4832`. The selected repository
owns three literal pinned subtree queries. Guard retains **139** rows,
with 52 Git, 82 filesystem and five process rows.
[Delivery sign-off](../../../009/931/retro/delivery.md).
[#936](https://github.com/kburson/aitm/issues/936) owns the two
provider retention blob writes.

The matched checkpoint for PR #933 records 1,906 Core unit and 29
integration cases, with 28 passing and one expected host skip. Core
integration is 1.50%. All 29 timings join authenticated outcomes.
Usage records 2,197 unit and 140 integration cases, all passing. Both
92% unit floors pass.
[Matched roster and timing](core-linux-duration-sample-933.json) ·
[Exact legacy inventory](guard-residuals-933.json).

[#937](https://github.com/kburson/aitm/issues/937) covers Core shard
artifacts and the unit floor receipt. [#938](https://github.com/kburson/aitm/issues/938)
covers private scope grant filesystem custody.

PR #935 delivered #934 at exact trunk
`78cbe3848e55cbbd3e9db8982c6a87e8b68bee8f`. Three wake directory
calls use the selected filesystem, leaving **136** rows, with 52 Git,
79 filesystem and five process. [Delivery sign-off](../../../009/934/retro/delivery.md)
· [Exact legacy inventory](guard-residuals-935.json).

The matched suite at PR #935 records 1,906 Core unit and 29 integration
cases (1.50%), with 28 integration passes and one expected host skip.
All 29 timings match their outcomes. All 2,338 Usage cases passed,
including 2,198 unit and 140 integration cases. Both 92% unit floors
pass. [Matched roster and timing](core-linux-duration-sample-935.json).

[#940](https://github.com/kburson/aitm/issues/940) owns the three Core
review command byte reads.

[#941](https://github.com/kburson/aitm/issues/941) owns the fast-shadow
scratch and source workspace filesystem operations, with ordinary
Linux native fixture evidence and independent source review.

PR #939 delivered #936 at exact trunk
`aba4a288c4175a63ed6bb2a3be955bd7ee90278a`. The selected
repository owns both provider retention object writes. Guard retains
**134** rows, with 50 Git, 79 filesystem and five process rows.
[Delivery sign-off](../../../009/936/retro/delivery.md).

[#943](https://github.com/kburson/aitm/issues/943) owns the four
read-only Git discovery calls in Core verification capture.

PR #942 delivered #937 at exact trunk
`7767c10112d6e4da874970150b3d1996a720871b`. Selected filesystem
operations cover duration, selection, plan, lane and unit-floor
receipt paths. Guard retains **129** rows, with 50 Git, 74 filesystem
and five process rows. [Delivery sign-off](../../../009/937/retro/delivery.md).

[#945](https://github.com/kburson/aitm/issues/945) owns the selected
literal object, ancestry and reflog reads in the delivery proof path.
[Completed native dependency evidence](fulfilled-native-dependencies.md)
preserves dependency history while leaving space for open follow-ups.

[#947](https://github.com/kburson/aitm/issues/947) owns the six
read-only isolated-qualification source binding fingerprints.

PR #944 delivered #938 at exact trunk
`98047a8d2fd64f5e75ea133b1bcb9a908ccc3e01`. Selected filesystem
custody preserves grant publication before retirement. Guard retains
**125** rows, with 50 Git, 70 filesystem and five process rows.
[Delivery sign-off](../../../009/938/retro/delivery.md) ·
[Exact legacy inventory](guard-residuals-944.json).

Matched Linux evidence records 1,906 Core unit and 29 integration
cases (1.50%), with 28 integration passes and one expected host skip.
All 29 integration timings match outcomes. All 2,339 Usage cases
passed, including 2,199 unit and 140 integration. Both 92% floors pass.
[Matched roster and timing](core-linux-duration-sample-944.json).

[#948](https://github.com/kburson/aitm/issues/948) owns the three
private install and precise inactive-version prune filesystem sites.

[#950](https://github.com/kburson/aitm/issues/950) owns the three
forward-repair Git reads and commit sites. [Residual custody triage](next-slices-944.md)
records worktree, proof, installer, report and runner contracts with
Linux witness options.

PR #946 delivered #940 at exact trunk
`c68ff6ef7d16d447acb6c21f3e6b96c4e49e18a8`. Three review byte
inputs use selected filesystem custody. Guard retains **122** rows,
with 50 Git, 67 filesystem and five process rows.
[Delivery sign-off](../../../009/940/retro/delivery.md).

Matched Linux evidence records 1,910 Core unit and 29 integration
cases (1.50%), 28 integration passes and one expected host skip.
All 29 timings match outcomes. All 2,339 Usage cases passed.
Both 92% unit floors pass. [Matched roster and timing](core-linux-duration-sample-946.json).

[#951](https://github.com/kburson/aitm/issues/951) owns the two locked
workspace uv process calls. Existing TIA capture and category behavior
retain their exact subprocess contracts.

PR #949 delivered #941 at exact trunk
`33601cc89106229c763df5114bf178426b8f7b55`. Selected workspace custody
covers scratch, archive materialization and exact checkout observations.
Guard retains **117** rows, with 50 Git, 62 filesystem and five process
rows. [Delivery sign-off](../../../009/941/retro/delivery.md).

[#953](https://github.com/kburson/aitm/issues/953). Retire three calls for lease, exact unlink and sync. Preserve descriptor lifetime and owner recovery, with the existing offline Linux reap witness.

[#954](https://github.com/kburson/aitm/issues/954). Retire three calls for the continuity marker, first-write pin CAS and atomic ref transaction. Preserve expected absence, verification, deletion and recovery.

[#955](https://github.com/kburson/aitm/issues/955). Retire three exact receipt and policy file calls and both fingerprints for the exact origin merge-ref fetch. Preserve trusted roots, pre-read failure and validated fetch identity.

[#957](https://github.com/kburson/aitm/issues/957). Retire the three exact construction, pack write and pack import operations. Preserve binary objects, pinned exclusion order, source and target custody.

[#958](https://github.com/kburson/aitm/issues/958). Retire seven source-read, exclusive 0500 staging, sync and reopen calls. Preserve exact bytes and refusal with inert Linux fixtures and no external execution.

PR #952 delivered #943 at exact trunk
`abfdc33f69e12ec09ad4205e6ebf28f016b94cb2`. Four capture discovery
reads use selected Git. Guard retains **113** rows, with 46 Git, 62
filesystem and five process rows.
[Delivery sign-off](../../../009/943/retro/delivery.md).

PR #956 delivered #945 at exact trunk
`dec13e1325b4b42320256fdb6aeef3e5bc1d8071`. Eight literal delivery
proof queries use selected Git. Guard retains **105** rows, with 38
Git, 62 filesystem and five process rows.
[Delivery sign-off](../../../009/945/retro/delivery.md) ·
[Exact legacy inventory](guard-residuals-956.json).

Matched Linux evidence records 1,915 Core unit and 29 integration
cases (1.49%), with 28 integration passes and one expected host
skip, and 2,199 Usage unit and 140 integration cases. All 2,339 Usage
cases passed. Both 92% unit floors passed.
[Matched roster and timing](core-linux-duration-sample-956.json).

[#960](https://github.com/kburson/aitm/issues/960). Select exact object path, isolated bare initialization and alternate bytes. Retain selected runtime profile and source custody, with offline Linux proof.

[#961](https://github.com/kburson/aitm/issues/961). Select no-follow owner config and exact inbox staging enumeration under the existing publication lock. Preserve pinned scope and return zero for a missing inbox.

[#962](https://github.com/kburson/aitm/issues/962). Retire four trusted control and receipt I/O calls. Preserve trusted checkout scope, exact bytes and isolated offline Linux proof.

[#964](https://github.com/kburson/aitm/issues/964). Retire three selected subtree and private capsule staging calls. Preserve exact prefix selection, relative input evidence, modes and cleanup.

[#965](https://github.com/kburson/aitm/issues/965). Reuse selected private artifact directory and receipt writes. Retire three calls, preserving exact 0700 creation, duplicate refusal and canonical timing and summary bytes.

PR #959 delivered #947 at exact trunk
`708142d43ed92a4d505d085ba1c1eef49c116691`. Six exact source-binding
fingerprints retired. Guard retains **99** rows, with 36 Git, 60
filesystem and three process.
[Delivery sign-off](../../../009/947/retro/delivery.md).

Matched Linux evidence records 1,915 Core unit and 29 integration
cases (1.49%), 28 integration passes and the expected host skip.
It records 2,201 Usage unit and 141 integration cases, all 2,342
passing. Both 92% unit floors pass.
[Matched roster and timing](core-linux-duration-sample-959.json).

[#966](https://github.com/kburson/aitm/issues/966). Retire four exact configured-remote, symbolic default and CLI policy or workflow calls. Preserve trusted text and local discovery semantics.

PR #963 delivered corrected #948 at exact trunk
`4dbcc74d5477ccb6c21e0e016594b738edfba8fa`. Selected installer staging
and held-descriptor prune preserve exact directory custody. Guard
retains **96** rows, with 36 Git, 57 filesystem and three process rows.
[Delivery sign-off](../../../009/948/retro/delivery.md).

[#968](https://github.com/kburson/aitm/issues/968). Retire three exact pinned report fetch and private ref cleanup rows. Preserve retries, registration and file transport evidence.

[#969](https://github.com/kburson/aitm/issues/969). Move one verified workflow provenance call to the exact runner allowance. Preserve the command and fixed workflow step, and authenticate the shallow run source and tree.

[#970](https://github.com/kburson/aitm/issues/970). Retire three remaining report history, artifact staging and push paths. Preserve exact report bytes, 16 MiB bound, authority and bounded retry.

The [Linux Git preflight](linux-git-preflight-708142d.md) at the
99-row tree observed 66 starts in the same 11 approved Linux witnesses,
with each below ten. Concurrently covered workflow groups recorded
4,934 tests with zero starts and zero failed execs. This local Linux
checkpoint preserves the historical matched three-host C04 receipt.

[#973](https://github.com/kburson/aitm/issues/973). Retire two trusted gate reads. Preserve text decoding, exact base bytes and duplicate or missing input refusal.

[#974](https://github.com/kburson/aitm/issues/974). Retire two fixed package-resource reads through selected ownership, preserving validated dates, exact resource text and pricing policy.

PR #967 delivered #950 at exact trunk
`5cf31a8c7acf218154e8f7b78e2e00a38c2fc9e3`. The selected repository
owns three exact forward-repair operations. Guard retains **93**
rows, with 33 Git, 57 filesystem and three process rows.
[Delivery sign-off](../../../009/950/retro/delivery.md) ·
[Exact legacy inventory](guard-residuals-967.json).

Matched Linux evidence records 1,918 Core unit and 29 integration
cases (1.49%), with 28 passing and one expected host skip. All 29
integration timings join exact outcomes. Usage passed all 2,343 cases,
with 2,201 unit and 142 integration. Both 92% unit floors pass.
[Matched roster and timing](core-linux-duration-sample-967.json).

[#975](https://github.com/kburson/aitm/issues/975). Retire three private scratch directory calls, preserving exact names, ordering, exclusive 0700 custody and inert offline verification.

[#976](https://github.com/kburson/aitm/issues/976). Retire three run-directory and manifest publication calls. Preserve exact mode, directory exclusivity, manifest digest ordering and raw bytes.
#951 / #972 retired two process fingerprints through the selected workspace uv runner. Exact trunk Linux passed on a6e97acad3a2abae6d08f7ba33b5ba1c3dee7a4d (run 47310570838). The guard now retains 91 legacy rows (33 Git, 57 filesystem, 1 process).
[#971](https://github.com/kburson/aitm/issues/971). Route the exact dashboard regular-file bounded binary input through selected filesystem. Preserve leaf no-follow, nonblocking FIFO refusal, cap and error mappings. Retires two filesystem rows.

[#978](https://github.com/kburson/aitm/issues/978). Route the pilot’s selected private descriptor open and validation through the existing narrow filesystem. Retain ACL, no-follow, bounded read and inode checks. Retires two filesystem rows. Inert fixtures only.

[#979](https://github.com/kburson/aitm/issues/979). Select the dashboard’s literal planning fetch and remote-tracking ref lookup while preserving cwd, diagnostics, command substitution and ref custody. Retires two Git fingerprints. Offline file fixtures only.

[#980](https://github.com/kburson/aitm/issues/980). Use one exact private UTF-8 filesystem adapter for the map, compare and changed-path inputs. Preserve validation order, text and error behavior, command modes, output and standalone trusted-base execution. Retires three filesystem rows.

[#982](https://github.com/kburson/aitm/issues/982). Retire four direct CLI filesystem reads for managed intent, description and split scope, and idea or draft body. Preserve exact bytes, corresponding newline behavior and error outcomes.

[#983](https://github.com/kburson/aitm/issues/983). Select exact reads of the pinned per-test inventory and selector provenance, preserving digest and fallback behavior. Retire two filesystem fingerprints.

[#953 / #977](https://github.com/kburson/aitm/pull/977) retired three supervisor filesystem fingerprints. Exact trunk Linux [passed](https://github.com/kburson/aitm/actions/runs/47311687683) at `3a9b95b924abffd2605035c09c047e85beb92e24`. Remaining 88 legacy rows comprise 33 Git, 54 filesystem and one process. [Delivery sign-off](../../../009/953/retro/delivery.md).

[#985](https://github.com/kburson/aitm/issues/985). Retire two managed-delivery Git observations through selected routes, preserving exact remote planning bytes, clone-common directory and fence facts. Use disposable file remote and retain fake decision tests.

[#986](https://github.com/kburson/aitm/issues/986). Select the verifier output-file write and preserve exact UTF-8 bytes, stdout and pass/hold behavior. Retire one filesystem fingerprint without changing trust controls.

[#987](https://github.com/kburson/aitm/issues/987). Select exact local Git ref and tree observations for lifecycle implementation source revalidation and retained publication recovery. Preserve all checked and refused outcomes. Retires two Git fingerprints.

[#954 / #981](https://github.com/kburson/aitm/pull/981) retired three continuity Git fingerprints. Exact trunk Linux [passed](https://github.com/kburson/aitm/actions/runs/47312625555) at `e60be7c75e44c5935496daf2e9ec70331f5a32d9`. Remaining 85 rows comprise 30 Git, 54 filesystem and one process. [Delivery sign-off](../../../009/954/retro/delivery.md).

[#989](https://github.com/kburson/aitm/issues/989). Select exact hooks-path and HEAD reads including linked worktrees, configured hook paths and existing native decoding or failures. Retires two Git fingerprints and preserves R02.

[#990](https://github.com/kburson/aitm/issues/990). Select the isolated pilot’s exact owner-proof public companion read and preserve owner proof order, raw bytes and native failures. Inert files and fake issuance only. Retires one filesystem fingerprint.

[#955 / #984](https://github.com/kburson/aitm/pull/984) retired five fast-shadow Git, filesystem and process fingerprints. Exact trunk Linux [passed](https://github.com/kburson/aitm/actions/runs/47314175621). The [exact legacy inventory](guard-residuals-984.json) has 80 rows, 29 Git and 51 filesystem. All legacy process fingerprints are retired. [Delivery sign-off](../../../009/955/retro/delivery.md).

[#991](https://github.com/kburson/aitm/issues/991). Select two setup diagnostics reads and two initialization directory provisions with original modes, symlink checks, retry and order. Retires four filesystem fingerprints.

[#992](https://github.com/kburson/aitm/issues/992). Select scoped tree and retained ref/blob reads with exact pinned observations, preserving each provider’s missing/error and custody behavior. Retire three Git fingerprints.

[#994](https://github.com/kburson/aitm/issues/994). Select one recovery export directory provision, preserving ambient permissions, stable implementation retries and unique non-implementation refusal. Retire one filesystem fingerprint.

[#957 / #988](https://github.com/kburson/aitm/pull/988) retired three selected transformation Git fingerprints. Exact trunk Linux [passed](https://github.com/kburson/aitm/actions/runs/47315004427). Remaining 77 legacy rows comprise 26 Git and 51 filesystem. Authenticated matched candidate evidence on the identical tree accounts for 1,925 Core unit and 29 integration cases (1.48%, 28 passed and one expected host skip), 2,201 Usage unit and 142 integration cases (all 2,343 passed), and both 92% unit floors. [Matched outcomes and timing](core-linux-duration-sample-988.json) · [Delivery sign-off](../../../009/957/retro/delivery.md).

[#995](https://github.com/kburson/aitm/issues/995). Select first-parent event-history and scoped claim path observations with exact order, encoding and failure behavior. Retires two Git fingerprints.

[#996](https://github.com/kburson/aitm/issues/996). Reuse selected changed-path records for incremental index maintenance while preserving exact trees, removed paths and conservative fallbacks. Retires one Git fingerprint.

[#958 / #993](https://github.com/kburson/aitm/pull/993) retired seven filesystem rows on corrected exact trunk after fixing the search-only source-directory regression. [Linux CI](https://github.com/kburson/aitm/actions/runs/47316339862) and the native inert fixture passed. Remaining 70 legacy rows comprise 26 Git and 44 filesystem. [Delivery sign-off](../../../009/958/retro/delivery.md).

[#960 / #997](https://github.com/kburson/aitm/pull/997). Selected delivery object custody retired two Git and one filesystem fingerprints. Both Git object formats preserved source visibility, isolated scratch mutation and cleanup in offline Linux. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47317143129) passed. Remaining 67 legacy rows comprise 43 filesystem and 24 git. [Delivery sign-off](../../../009/960/retro/delivery.md).

[#961 / #998](https://github.com/kburson/aitm/pull/998). Private monitor configuration and inbox migration retired two filesystem rows, using exact existing no-follow and pinned descriptor operations. Offline Linux verified search-only input and missing inbox behavior. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47318032213) passed. Remaining 65 legacy rows comprise 41 filesystem and 24 git. [Delivery sign-off](../../../009/961/retro/delivery.md).

[#962 / #999](https://github.com/kburson/aitm/pull/999). Scheduled shadow custody retired four filesystem rows. Trusted controls and original receipt bytes and failure behavior passed the offline Linux cases. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47318826527) passed. Remaining 61 legacy rows comprise 37 filesystem and 24 git. [Delivery sign-off](../../../009/962/retro/delivery.md).

[#964 / #1000](https://github.com/kburson/aitm/pull/1000). Retained review capsule custody retired one Git and two filesystem rows. Offline native Git and filesystem checks preserved scope, exact bytes and existing scratch modes. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47319538226) passed. Remaining 58 legacy rows comprise 35 filesystem and 23 git. [Delivery sign-off](../../../009/964/retro/delivery.md).

Authenticated matched Linux results on the same landed tree record 1,930 Core unit and 29 integration cases (1.48%, 28 passed and one expected host skip). Usage passed all 2,345 cases, 2,203 unit and 142 integration. Both 92% unit floors passed. [Exact matched timing and outcomes](core-linux-duration-sample-1000.json).

[#965 / #1001](https://github.com/kburson/aitm/pull/1001). Hosted category artifact custody retired three filesystem rows. Offline Linux fixtures preserved exact receipt publication and private 0700 mode. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47320455323) passed. Remaining 55 legacy rows comprise 32 filesystem and 23 git. [Delivery sign-off](../../../009/965/retro/delivery.md).

[#966 / #1002](https://github.com/kburson/aitm/pull/1002). Setup input custody retired two Git and two filesystem fingerprints. Linux fixtures verified configured remote path, symbolic default branch, and original text decoding. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47321088083) passed. Remaining 51 legacy rows comprise 30 filesystem and 21 git. [Delivery sign-off](../../../009/966/retro/delivery.md).

[#968 / #1003](https://github.com/kburson/aitm/pull/1003). Selected report fetch and cleanup retired three Git fingerprints. The corrected named origin retained configured upload behavior and preserved FETCH_HEAD, tags and tracking refs in the exact offline Linux fixture. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47321817537) passed. Remaining 48 legacy rows comprise 30 filesystem and 18 git. [Delivery sign-off](../../../009/968/retro/delivery.md).

[#969 / #1004](https://github.com/kburson/aitm/pull/1004). One historical Effort provenance Git entry moved to its exact verified Ubuntu workflow runner permission. The authenticated historical artifact bound commit and tree and retained the shallow-checkout parent limitation. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47322486469) passed. Remaining 47 legacy rows comprise 30 filesystem and 17 git. [Delivery sign-off](../../../009/969/retro/delivery.md).

[#970 / #1005](https://github.com/kburson/aitm/pull/1005). Three legacy Git rows retired. The initial exact candidate failed native rewind readback; the reviewed fix passed the stale-lease, scoped ref refresh, exact retry, and symbolic alias cleanup checks under both Linux Git runtimes. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47324364477) passed. Remaining 44 legacy rows comprise 30 filesystem and 14 git. [Delivery sign-off](../../../009/970/retro/delivery.md).

[#971 / #1006](https://github.com/kburson/aitm/pull/1006). Two legacy filesystem fingerprints retired. The Linux-only dashboard fixture verified exact bounded reads, regular-file behavior, and nonblocking FIFO and leaf symlink refusal. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47325054530) passed. Remaining 42 legacy rows comprise 28 filesystem and 14 git. [Delivery sign-off](../../../009/971/retro/delivery.md).

[#973 / #1007](https://github.com/kburson/aitm/pull/1007). Trusted Python evidence gate retired two filesystem entries. Exact text reads and base-policy byte digest checks were preserved and verified with the previous trusted gate. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47325676257) passed. Remaining 40 legacy rows comprise 26 filesystem and 14 git. [Delivery sign-off](../../../009/973/retro/delivery.md).

[#974 / #1008](https://github.com/kburson/aitm/pull/1008). Selected package rates retired two legacy filesystem entries. Offline Linux wheel installation verified exact source and installed bytes and the missing-resource failure behavior. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47326362642) passed. Remaining 38 legacy rows comprise 24 filesystem and 14 git. [Delivery sign-off](../../../009/974/retro/delivery.md).

[#975 / #1009](https://github.com/kburson/aitm/pull/1009). Selected scratch directory creation retired three filesystem fingerprints. Disposable inert Linux fixtures verified 0700 modes, exact creation order, refusal and cleanup. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47327098452) passed. Remaining 35 legacy rows comprise 21 filesystem and 14 git. [Delivery sign-off](../../../009/975/retro/delivery.md).

[#976 / #1010](https://github.com/kburson/aitm/pull/1010). Core verification artifact custody retired three filesystem fingerprints. Linux fixtures verified the selected directory modes and manifest bytes, exclusive creation and digest ordering. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47327759051) passed. Remaining 32 legacy rows comprise 18 filesystem and 14 git. [Delivery sign-off](../../../009/976/retro/delivery.md).

Matched authenticated candidate evidence on the same verified landed tree records 1,937 Core unit and 29 integration cases (1.48%, 28 pass and one expected host skip). All 2,352 Usage cases passed, including 2,209 unit and 143 integration. Both 92% floors passed. [Exact matched timing and outcomes](core-linux-duration-sample-1010.json).

[#978 / #1011](https://github.com/kburson/aitm/pull/1011). Bounded pilot input removed two legacy filesystem rows through existing exact private filesystem operations. Inert Linux checked the exact size bound, ACL/descriptor order and closure on success or refusal. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47328418431) passed. Remaining 30 legacy rows comprise 16 filesystem and 14 git. [Delivery sign-off](../../../009/978/retro/delivery.md).

[#979 / #1012](https://github.com/kburson/aitm/pull/1012). Dashboard checkout retired two Git fingerprints. Existing G08 custody retained five measured starts. The isolated Linux Git and Make checks verified configured fetch and lookup output, early failures, and the exact missing-Make skip. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47329054695) passed. Remaining 28 legacy rows comprise 16 filesystem and 12 git. [Delivery sign-off](../../../009/979/retro/delivery.md).

[#980 / #1013](https://github.com/kburson/aitm/pull/1013). CI path-map input custody retired three filesystem rows. The exact copied selector retained standalone invocation, UTF-8 decoding, validation order and fallback. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47329759637) passed. Remaining 25 legacy rows comprise 13 filesystem and 12 git. [Delivery sign-off](../../../009/980/retro/delivery.md).

[#982 / #1014](https://github.com/kburson/aitm/pull/1014). Selected four Core CLI reads while preserving exact scope bytes, strict UTF-8 draft decoding, native newline conversion, and rejection and validation order. Retired four legacy filesystem rows. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47330763917) passed. Remaining 21 legacy rows comprise 9 filesystem and 12 git. [Delivery sign-off](../../../009/982/retro/delivery.md).

[#983 / #1015](https://github.com/kburson/aitm/pull/1015). Routed the two exact TIA working-tree reads through their filesystem boundary with historical pins, byte identity, selector provenance and full-suite fallback preserved. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47331472211) passed. Remaining 19 legacy rows comprise 7 filesystem and 12 git. [Delivery sign-off](../../../009/983/retro/delivery.md).

[#985 / #1016](https://github.com/kburson/aitm/pull/1016). Selected the exact managed delivery planning and common-directory Git observations. Matched remote bytes and errors, retained native path and legacy fence trim behavior, and retired two Git fingerprints. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47332276692) passed. Remaining 17 legacy rows comprise 7 filesystem and 10 git. [Delivery sign-off](../../../009/985/retro/delivery.md).

[#986 / #1017](https://github.com/kburson/aitm/pull/1017). Selected the trusted receipt writer and retired one exact filesystem fingerprint. The new test checks native line endings and exact UTF-8 bytes. Both fresh reviews passed after the initial LF assumption was corrected. The delivered base verifier authenticated the corrected reviewed tree. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47333468388) passed. Remaining 16 legacy rows comprise 6 filesystem and 10 git. [Delivery sign-off](../../../009/986/retro/delivery.md).

[#987 / #1018](https://github.com/kburson/aitm/pull/1018). Selected repository Git reads for lifecycle source revalidation and retained recovery, with exact ref/commit/tree, checked failure and unchanged refusal order evidence. Retired two legacy Git fingerprints. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47334105627) passed. Remaining 14 legacy rows comprise 6 filesystem and 8 git. [Delivery sign-off](../../../009/987/retro/delivery.md).

[#989 / #1019](https://github.com/kburson/aitm/pull/1019). Selected exact Git hook-path and raw HEAD observations, preserving configured and linked-worktree paths, native decoding and checked refusal order. Retired two Git entries and kept the approved hook witness. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47334743514) passed. Remaining 12 legacy rows comprise 6 filesystem and 6 git. [Delivery sign-off](../../../009/989/retro/delivery.md).

[#990 / #1020](https://github.com/kburson/aitm/pull/1020). Selected the isolated pilot public companion reader. Exact path, generation order, opaque bytes and native failures passed inert verification. Retired one legacy filesystem fingerprint. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47335530591) passed. Remaining 11 legacy rows comprise 5 filesystem and 6 git. [Delivery sign-off](../../../009/990/retro/delivery.md).

[#991 / #1021](https://github.com/kburson/aitm/pull/1021). Moved setup doctor receipt and ignore reads and setup directory provisions through selected filesystem operations. Real fixtures verified bytes, symlink rules, modes and idempotent interruption recovery. Retired four legacy filesystem fingerprints. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47336246191) passed. Remaining 7 legacy rows comprise 1 filesystem and 6 git. [Delivery sign-off](../../../009/991/retro/delivery.md).

[#992 / #1022](https://github.com/kburson/aitm/pull/1022). Selected Git for retained identity and local backlog records. Native evidence verified scoped NUL paths and immutable observed blob bytes; fakes preserved missing and error outcomes and refusal order. Retired three exact legacy Git entries. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47336987385) passed. Remaining 4 legacy rows comprise 1 filesystem and 3 git. [Delivery sign-off](../../../009/992/retro/delivery.md).

[#994 / #1023](https://github.com/kburson/aitm/pull/1023). Selected binding recovery directory provisioning and preserved ambient modes, stable retry, unique refusal and receipt order. Retired the final legacy filesystem row. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47337624645) passed. Remaining 3 legacy rows comprise 3 git. [Delivery sign-off](../../../009/994/retro/delivery.md).

[#995 / #1024](https://github.com/kburson/aitm/pull/1024). Selected Git for first-parent rule-trip history and scoped claim custody. Literal matching, order, pinned path and revision, refusal, and exact record checks are preserved. Retired two Git fingerprints. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47338333951) passed. Remaining 1 legacy rows comprise 1 git. [Delivery sign-off](../../../009/995/retro/delivery.md).

[#996 / #1025](https://github.com/kburson/aitm/pull/1025). Selected the incremental-index native NUL path reader and preserved removal and whole-scope fallback semantics. The final fingerprint is retired and the guard now has zero legacy entries pending removal of the empty key. [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47339021172) passed. The exact guard policy has zero legacy rows. [Delivery sign-off](../../../009/996/retro/delivery.md).

[#695 / #1026](https://github.com/kburson/aitm/pull/1026). Retired the temporary allowlist after reconciling all 242 original fingerprints. The exact policy rejects legacy entries. Matched Linux outcomes preserved both 92% unit floors and the Core integration limit, with 29 authenticated timings. All 4,985 observed Linux workflow nodes passed with zero Git launches and zero failed execs. [Final acceptance](../plan/final-acceptance.md). [Exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47340336344) passed. The exact guard policy has zero legacy rows. [Delivery sign-off](../../../006/695/retro/delivery.md).
