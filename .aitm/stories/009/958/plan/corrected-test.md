# Corrected executable staging candidate

Initial candidate `850e37ed62bc74dfed01c22c809f86aa9e3cd1e1` is rejected.
Independent review reproduced denial when the selected file was readable
through a search-only parent. The source adapter opened the parent directory
for reading, while the prior direct native source open required search access.

The corrected Test candidate is PR #993 head
`1dae2256c3be6278bf1b1d3a1a76da1061c420e1`, exact tree
`bc99b6f3c29641e1477c888441225a940aee53c6`, base
`65d0ae02be5478ce31d129c7913492c2fd9cc117`. The existing staged fixture
fails on the initial candidate and passes with the selected direct, no-follow,
nonblocking source open. The staged target remains pinned through reopen
and rejects a different inode containing identical bytes. Local and
non-root offline Linux each passed all 17 inert tests.
