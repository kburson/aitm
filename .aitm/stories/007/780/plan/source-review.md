# Independent source review of PR #788

**Disposition** · ACCEPT.

- Base `7e474d358d34f9aea1c1210e0c532d6bf9d1fb00`
- Head `f412de43f4ebdd5a888aa158c0c6997c53a94755`
- Reviewed tree `827788e28de2c563ec97d18fe65ffd8ba04e06df`

Snapshot export uses the private filesystem adapter for readback, bounded writes, selected staging and identity-aware cleanup. Exact snapshots, no-clobber publication, mode, competing publication, and native staging replacement retain explicit witnesses. A fake verifies exact bytes and selected path replacement policy. The adapter removes exactly fifteen direct filesystem rows.

## Exact transcript and installer custody refresh

- Base `40022f2123fb1e1de6c3b3b87e23776b7d94ead9`
- Head `1501c8cd1b177fdcb71eea90f9638eb0c39ed333`
- Reviewed tree `57b7639de147ed90c091769aaba638c7af550ed5`

Independently checked the previously accepted export implementation and direct export tests are byte-identical. The sole port addition is descriptor-relative empty leaf removal, retaining the landed installer modes and link/executable methods. Shared test additions exercise separate activation and publication paths. The guard preserves existing additions and retires exactly 15 export calls. The author reported 187 focused and 2,175 Darwin fast-unit tests passing, with anchored guard and lint.

## Literal trunk refresh

- Base `0996eb17b34259747621cc32a29eef7d9bb73864`
- Head `d6448a5945da07eef949080b8f2ac33d6ef886e1`
- Reviewed tree `dbdd51b9706c9eaaaa6a1fd37a31eb22dd0fba57`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `bc37cb70e40dc0f16c22f6a931402565806b44c7`
- Head `7282b7f062bcf7c74e152b5a82e3fea70217511a`
- Reviewed tree `5c0bbaf7dad67973bd26ca3dd27acfa52807f0c1`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `8f9660850e00c44b30b9c7358117c5e64f036921`
- Head `e9d231780262068d1a69e0732454cd6a414f8a21`
- Reviewed tree `53545144f4d2f5438b767ea8e03a8ecbb950709a`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `f2669b2e7b1bbce0316676f5d701254d5a1ceaeb`
- Head `0fe5d3f3dc5817b67c3d226b545d532d08f45e76`
- Reviewed tree `a1272d2c880cd4719d4e0f93e660bf8fb7b1e0aa`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `b44b2e338e03aac0d5d54667a4149b07a1c68e44`
- Head `38b049bf7cfaba7769df18569420bd5428807786`
- Reviewed tree `46549d6d1297f5004295387564593e06c3031a06`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `e846ed4517eb0d67ec54865450ea30b07c40e698`
- Head `d646c4859b697278c6f05890c6ca7eb3d9a13593`
- Reviewed tree `e43c2211c697f89692060773b26f934a4e4965e7`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `d64517282c96571da3a4c2bed5dcfddfebc78e25`
- Head `c795996ee866539fc3ef7b7943c76f1a00dc29f1`
- Reviewed tree `72f08f98eb45ef8226f9bad1cd4e28c70f1883b9`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `467d63274f958280914e486464541d5651d6d329`
- Head `41eb891976fc6c8a40fcdb50025b4700835152a6`
- Reviewed tree `f29488d7cfe6e7b19b359539321ed365f02485ba`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Independent corrected one-filesystem custody review

- Base `29d89826ee2d57257b7d6a71ef8af991cf4dc6b9`
- Head `76ea7b7f5ed2b7f9ca5c6d8db61e410e9df68cbc`
- Reviewed tree `fd5fe758d5b64617b30a82af6392c8ac599c3f1b`

SPR accepted the corrective source and verified ordered hosted parents and matching tree. The selected filesystem now owns ancestry, identity, relative names, pinned directory and file descriptors, ACL, UID, exact bytes, sync and close for the complete publication route. The opaque regression invokes real verification and rejects any default adapter use after selection. It preserves read-only and no-clobber publication semantics. Independent 104 tests on Darwin, actual same-path publication and replacement cases, anchored guard and diff passed. The 15 intended legacy fingerprints retire with one adapter boundary.

## Literal trunk refresh

- Base `3f6a5ff3ecaa9f63f5c9b29f77e9a5fe067b46a7`
- Head `306b24f9bb44282a5333242d6e48343d91e023aa`
- Reviewed tree `b98134991746815791736513d5bf3a4a1a37cec0`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `f647a346d2cad1410caf1f3e970db4a76154e504`
- Head `df2502fcac43079992adc34aa19dfda44eee2627`
- Reviewed tree `6e315f7f5e42dbb9fd873d17a76d10e186b0d8c9`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

For the exact capture/binding refresh, the required hosted Darwin ACL/FSEvents/atomic rename lane and Windows wheel/canonical bytes lane passed. The opaque authority checks and native candidate evidence still apply to the byte-identical Usage paths. [Darwin native lane](https://github.com/kburson/aitm/actions/runs/47084318493/job/144176169046) · [Windows portability lane](https://github.com/kburson/aitm/actions/runs/47084318592/job/144176168657)

Tested merge `1a575d4f930d0ede4ac1f58f10bc36599b432bfd`.
