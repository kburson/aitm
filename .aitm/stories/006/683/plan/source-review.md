# Independent source review of PR #728

**Disposition** · ACCEPT.

- Base `e4a19ff05a0c2998e16df3e17735eef6cfbcfd19`
- Head `640db2c6144030c20d6a2fa1c21658b54657c981`
- Reviewed tree `b84a99e478c7f046d5bb4348a1e0b9592d01602c`

The MacOSLane adapter directly runs a native child and descendant with allowed scratch reads and writes and observed denial of outside reads, writes and loopback traffic. Fake capability controls verify behavior when the required helper or host implementation is unavailable. The reviewed adapter and witness code is byte-identical after refreshing the policy; 38 targeted cases passed on macOS arm64.

## Literal trunk refresh

- Base `0f53cd414e5e09c09738f4e4863d331c7821cf94`
- Head `7471433f2e9f9e9f7ec605fbb65498f6ed4e84b2`
- Reviewed tree `aef2143462ccbb38b74104c743aafae6d9368fb8`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Independent refreshed Darwin containment acceptance

- Base `0f53cd414e5e09c09738f4e4863d331c7821cf94`
- Head `7471433f2e9f9e9f7ec605fbb65498f6ed4e84b2`
- Reviewed tree `aef2143462ccbb38b74104c743aafae6d9368fb8`

Verified ordered hosted parents and byte-identical accepted Darwin adapter and C36 witnesses. The incoming shared ProcessLaunch definition retains its behavior. Actual Darwin arm64 stock sandbox-exec allowed the child and descendant to write exact scratch bytes and refused outside fixture read, write, metadata and loopback access. All 22 focused cases passed without skips, including 13 C36 cases. Exact guard retires four legacy rows, adds two precise adapter owners and preserves runner policy.

## Literal trunk refresh

- Base `7ec8cecfd679ebe2a7342b08681ebd616fcfc562`
- Head `43d5ccf0995e1602244528e287884eefe9fecbe3`
- Reviewed tree `a9d396595f40f282422548d19cc10010ed96cbb1`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `467d63274f958280914e486464541d5651d6d329`
- Head `18ba4d63a22cc798e91d1e90862ca1a7b5455a89`
- Reviewed tree `93f59fcefe9330ebf9e9a7b96dcb89382573d2c3`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `0131e205003d2fb71efe11ba37cb8e4198090780`
- Head `85d0a85d4cfa46a7dc4c2c67dd12b5ac31ebdd5e`
- Reviewed tree `1e691556a3e23729ef2024f26d0bd83b234c744e`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `29d89826ee2d57257b7d6a71ef8af991cf4dc6b9`
- Head `8e579bd3a6d2702085333802e77216273fd2a592`
- Reviewed tree `de6b000f256aeaf7d1719384433befd854805a7c`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `72feefa8fff91127a1eae229c294f1e96b884ea3`.
