# Independent source acceptance

- Base `2153e03a411ca45c3916995caf3f50cba934f480`
- Head `0369624c0aaf6d502a1dbee54eb3895f7309cb39`
- Reviewed tree `6794de9904b5b7c02c68f0278880df757e50ac25`

Independent acceptance. CI incident SQLite now uses an explicitly selected stdlib transaction adapter. Timeout, FULL sync, immediate begin, commit, rollback, closure and CLI error mapping survive. Native busy/rollback/durable reopen and fake selected ownership passed. Sixty-six independent focused tests and standalone uninstalled CLI checks passed. Only the precise SQLite owner changes.

## Literal trunk refresh

- Base `1968a6ac3794c3fba43afd0a7a558400a468a8d9`
- Head `dc66459ef058752dd7f626419ee0d7ba6f3dd106`
- Reviewed tree `a95a6aecdcfa78bae16e0ee3bdd27e656cd697f7`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `508382ef218bd91e1c7f317fbcc771459ac03933`.
