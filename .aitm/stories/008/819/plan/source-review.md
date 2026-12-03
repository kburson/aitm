# Independent source acceptance

- Base `486637e923db35f501806c4992f1db0c0b1b85c3`
- Head `556a81d786ec875ada17eeafe72360ed40f17857`
- Reviewed tree `ac8b1e28b39e1fa60749f8df4fa34f813541b1bc`

Independent review accepted the exact candidate. Provider commit/tree, regular blob mode, length/hash, byte equality and final issuer/attempt readback retain their ordering. Unsafe or incomplete evidence cannot emit a green artifact. The selected descriptor-capability refusal follows existing incomplete handling. 57 independent tests passed including native exact read and symlink refusal plus fake mismatch and unsupported host. Author passed 169 focused tests. Exact guard retires one legacy row and catalogs three fake cases.

Tested merge `dcc9787f93e7545395741a85c4106fc6b9605981`.
