# Independent source review of PR #734

**Disposition** · ACCEPT.

- Base `7e474d358d34f9aea1c1210e0c532d6bf9d1fb00`
- Head `4ae7df22ee0a23f81d5f3750864973fba2a0ba36`
- Reviewed tree `32c4c5ea536364b15ec4159adf8db0aae08a068b`

Capture and review use typed confined bundle read/write operations with independent modes and bytes. Cleanup retains the selected directory descriptors throughout recursive operations, checks name and parent identity before proceeding, and preserves replacement bytes during tested races. POSIX exposes no conditional-inode rmdir for the final checked empty name. The real filesystem witness retains exact no-follow, mode, copy, sealing and cleanup proof; capture and review workflow inputs use fakes.

## Literal trunk refresh

- Base `7cb0a4949e9dea302b7ebcf57c91fb0794b11d4c`
- Head `dbd202bd4e0c9e8b0b762be0d454eea68b8fd79e`
- Reviewed tree `7ae6b87bb16cc79067cb42b16f0319ae60c1f098`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `0996eb17b34259747621cc32a29eef7d9bb73864`
- Head `61abb59b43111ea9466f9bfbb9bf14a810f67122`
- Reviewed tree `c6c9b8667d094b1f754d9a8886ec437695d4c6d1`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Exact composition with landed uv provisioning

- Base `b44b2e338e03aac0d5d54667a4149b07a1c68e44`
- Head `2908b8d5afc8e6aa157cf6e212a68d236e4c55f6`
- Reviewed tree `f5fc87ee258fbe25a943ca0e8ae3eb0ec8fe41fe`

Independently compared authored path sets and verified every reviewed product and test blob is byte-identical to the accepted candidate. The only C33 overlap was an import used by the former monolithic witness. The accepted C33 witness has no dependency on it. Landed uv and C34/C36 provisions remain intact. The author ran 226 focused installed-package cases, then separately verified six native C33, C34 and C36 witnesses on Darwin with uv 0.10.6.

## Literal trunk refresh

- Base `e846ed4517eb0d67ec54865450ea30b07c40e698`
- Head `925147dcf88fe3c8068b3c26b19a4e17365eb6e7`
- Reviewed tree `0162ff181c31b72609f064bf0905d75e2a81e45a`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `d64517282c96571da3a4c2bed5dcfddfebc78e25`
- Head `144b54628a0c4d77d8c24e6ebbdafbc563113723`
- Reviewed tree `bb4040a0efda1e909cc3922a471699c9160f59e5`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `cc637012af3ceba3f97f01a3e4fb79cc1c8f18bd`.
