# Exact journal durability review and disposition

Independent and cross-provider reviews passed PR #905, exact tree
`8ee174f7443af77f9f496f12db3e62736ac822dc`. The delegated disposition
accepts that tree. Exact patch SHA-256
`e26cc4409782f0df0c92b3ee3ec203881de3678ca08ab76b8cc0f2ac143b0838`.
Selected filesystem methods preserve path pinning, ACL and exact file
identity before sync, ordered DB/WAL/SHM and directory sync, finally
cleanup, identity recheck, and recovery after interrupted parent sync.

The Linux exact candidate passed 67 journal-store tests, with separate
native reopen/recovery and fake ordering/failure assertions. Five
legacy filesystem rows retired. [Signed candidate CI](https://github.com/kburson/aitm/actions/runs/47286682013),
[Core CI](https://github.com/kburson/aitm/actions/runs/47286681988) and
[Linux effort checks](https://github.com/kburson/aitm/actions/runs/47286682096)
passed.
