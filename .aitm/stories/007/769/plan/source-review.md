# Independent source review of PR #771

**Disposition** · ACCEPT the exact source below.

- Base `ec4d03fe9db00f950eab9bfe38aab2a2a7eb86d0`
- Head `6e600ef50c2852ecd2c50bcde302137bd2b33ff9`
- Reviewed tree `bcf05db6b19384fdda518cd575acd55ecfe75bfa`

The private filesystem adapter owns descriptor-relative locking, listing, file reads, publishing and acknowledgment. The caller still checks inode, ACL, byte limits and directory stability, with descriptor-relative no-follow entry checks and bounded replacement. The new native malformed-name case complements the fake-backed inbox policy and existing native custody tests. Exactly 18 legacy entries were retired.

## Literal trunk refresh

- Base `7b75b14ac1b0ef72025111ff97cb880eff5cb0f3`
- Head `fd490c2a24cb0205598c970fdc5aa459a1a4c9cb`
- Reviewed tree `7df9868f2c82e75ace68609c32d674e29600b8e6`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Shared fake fixture correction · ACCEPT

- Base `7b75b14ac1b0ef72025111ff97cb880eff5cb0f3`
- Head `2d2affa23b6411bf82da46a79183a46283810119`
- Reviewed tree `203038178b42c82f0a34557b93031de13e84cac4`

The exact prior test failure came from a fake fixture accessing the removed raw OS import. The six-line correction makes its same fake file listing available on the selected filesystem interface and preserves the separate legacy recovery-side fake. The production surface and remaining tests are byte-identical. All six formerly failing tests and 2,170 classified Darwin fast-unit cases passed.

## Literal trunk refresh

- Base `a7442d769b7a2794382906fe4efae5b13bf48579`
- Head `84b5b257ab3b88a9ee223d5330a2f15b98447cff`
- Reviewed tree `ef95eece4e0ba8f5717636034776541edce2d9bd`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `a0b23bccda62aa03b431f9e1bcbea228e0131604`
- Head `55b388e38d9f2c223d7eb079a6ad8ecd561451c4`
- Reviewed tree `983150e1429fbc32fe2aeac0fa446ac32eaf777c`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `3070b8c2ef6f891e201fecf154f908c450917e9e`.
