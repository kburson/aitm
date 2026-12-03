# Independent source acceptance

- Base `486637e923db35f501806c4992f1db0c0b1b85c3`
- Head `c3dd993e6db92d84a85a08425df1b9017c9cf4ad`
- Reviewed tree `226cac70eac5883847eb37656c8856ff5169d97b`

Independent review accepted the exact candidate after fixing split read/write ownership and removing the fixture shim. Selected publication, lookup and list retain exact record bytes and refusal semantics. Fake roundtrip proves selected record custody and keeps fallback poisoned. The existing native node covers replacement, file and directory sync, exact 0600 bytes and symlinked-root refusal. Recovery and ref fences preserve their original writer implementation. Independent five focused tests and guard passed. Author passed the locked 1,933-case suite with one native Linux-only skip on macOS.

## Literal trunk refresh

- Base `16081386ad8db480a63b2a517d92f15104a6cdf7`
- Head `1c8da2298890d55aa049f69eeeb72916ae071466`
- Reviewed tree `f7cd1b1e80bc3dd4276656722aca973bdafb2856`

Compared all prior reviewed product and test paths byte-for-byte. The incoming trunk changed disjoint paths. Reconciled the exact guard and catalog entries and passed the external-call guard.

Tested merge `284615c69af4f3c9eba190935d1c65458c694647`.
