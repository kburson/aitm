# Corrected exact report push candidate

Test is bound to [PR #1005](https://github.com/kburson/aitm/pull/1005), head
`1f1fb2a942d11298d61e03e030c336201d4545de`, base
`9f728d0ca61f2d7df84cf43962b96c434121a215`, and exact tree
`3aaa121ecc101f810fee59ddcd81119b66e9fc6b`.

The fix refreshes the strictly validated direct report-private ref through
the named planning transport, and deletes the private name without
dereferencing it. Disposable Linux Git 2.43.0 and 2.51.2 passed the native
rewind and safe retry check. Independent review reran the same check with
the Git release used to find the original failure. The existing expected-tip
lease rejected the stale push. The refreshed private ref allowed the fresh
child to publish exact report bytes with no resurrected parent. The new
native fixture is Linux-only and uses file transport.
