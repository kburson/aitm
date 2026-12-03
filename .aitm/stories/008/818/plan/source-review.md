# Independent source acceptance

- Base `486637e923db35f501806c4992f1db0c0b1b85c3`
- Head `72ef7422adff8fb6fdeaaeb0e59cd20daab33dc5`
- Reviewed tree `134fc4fecbbff0076bebbc04e351af47d662cf1b`

Independent review accepted the refreshed tree. The existing tracked native NTFS node calls PortableEffortFilesystem.load_bytes as used by the legacy reader and proves exact bytes and missing-file handling. Previous native authority and path checks remain intact. Fake export shape, digest and error behavior is preserved. Reviewer passed 33 Darwin cases and the anchored guard. Author passed 52 plus installed-wheel local filesystem evidence; Windows requires hosted execution.

## Literal trunk refresh

- Base `a7b48b724af01624cbbf8cfeeb3827908154b29b`
- Head `94c21980c8ff804e6e8a2325cb1903b433f3da73`
- Reviewed tree `b96ddb332b6033fdbedd19b141ec4bcd1f70b123`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

## Literal trunk refresh

- Base `a535d8aabd62f43103848d072d90d19b025cb6a3`
- Head `5b021a87c5d46c133b13f689faaed4405dac8918`
- Reviewed tree `9c3e1c9788cdfcd4697ce889b1c26a1e2d6894b5`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `620a48f8f536bc0c34e53d55bcb4505b2b1f59ab`.
