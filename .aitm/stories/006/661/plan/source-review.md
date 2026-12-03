# Independent source review of PR #730

**Disposition** · ACCEPT. Separate Codex author and independent reviewer.

- Base `b321c9e79f5f2b281ad3da78b08407ddcc9e50c9`
- Head `708c5c61d36b8ded71a3c2729cf87e750e027775`
- Reviewed tree `d6b6a9b55bfe437093734b817702363854ce27aa`

The reviewer first found that the ledger sourced ACL, account root and effective UID independently of the selected native filesystem. The revised code binds them to the same adapter as the pinned reads and locks. The helper compatibility entry points remain. Native APFS and Linux overlayfs proofs exercise ACL refusal and leaf/immediate-parent no-follow behavior. Linux additionally exercises access/default ACL cases. Qualification covers the named leaf and immediate parent and the same-account ACL boundary. The exact mechanical refresh preserved Usage implementation and tests byte-for-byte after the independent acceptance. The delivery agent ran 142 exact host, ledger and rollup tests and the package Ruff checks.

Tested merge `5bea466bc3c5411ba1745360df5f0415abd7f8e8`.
