# Independent source acceptance

- Base `e459a1e86744dbeebb6c419659be73c2931ae996`
- Head `e3bc6f350bca3373a7623d46f4634bf939ce41b1`
- Reviewed tree `d8da285550450d4c21b38c404cce9d36aa613175`

Independent reviewer ACCEPT. The selected SSH CLI verifies exact bytes and detached signature using the existing trusted signer, principal and namespace. The default standalone CI entry still fails closed for nonzero verification and I/O errors. Five focused tests, standalone help and anchored guard passed. Additional offline OpenSSH verification showed exact CRLF bytes, rejected a wrong namespace and confirmed private staging and cleanup. Three legacy filesystem and process fingerprints retire.

## Literal trunk refresh

- Base `dd0a924641f55e6961d30d6db46d5b4ec934cc68`
- Head `036be5de76ae2521131d6b1e763d0beebb915622`
- Reviewed tree `1ff42f180a96dd3e58acbdbb6115e013b2bb7175`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `d77add0b8c232f7524737716f4cc4aada75c84dc`.
