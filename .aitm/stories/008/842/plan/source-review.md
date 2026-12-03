# Independent source acceptance

- Base `4b10d26b42cc8c8e3247a07dae05014045d330b2`
- Head `fcebf03230275a9e30e4a357cd8e176acc3ce525`
- Reviewed tree `406a274b7dd1667f8f0e75cb12a88ef78c76bd9e`

Independent acceptance. Both Core sync recovery retained-ref reads use the same selected Git adapter primitive with exact native show-ref behavior. Symbolic recovery aliases, missing/dangling errors, and workflow authorization ordering remain. The stricter installed policy path still requires a fully qualified direct ref. Independent 109 focused tests, actual direct/symbolic/missing/dangling Git and exact guard verified two retirements.

## Literal trunk refresh

- Base `f8057aa96ff4d4d2490a3c96457d745106f1242b`
- Head `157a2b214b91e3cdbbdc8df0a5dbfeecf2e4d727`
- Reviewed tree `239058a33aaba1c4d1c6e6982c9451af62d855f7`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `119fc4a2b61f7317c96baa336ff8ba9bb4dc75c4`.
