# Isolated source custody disposition

Independent and cross-provider review passed exact tree
`eb9716d17cab872fab550826333562f73167d1c9`. The cross-provider
guard readback reviewed the complete five-entry semantic policy delta.
The delegated disposition accepts this tree. Binary patch SHA-256
`093ef139672bcc2dd5024481b9caecd57c14cce7b06272855019be367766daf6`.

Fixed Git, original status and tree arguments, timeouts, exact source
hashes and immutable issuer binding are preserved. The catalog keeps
real Git in the native integration lane, and both host projections match.
All 17 fixture cases passed offline on Linux without private credential
access or provider execution. Six direct fingerprints retired.

[Signed Linux CI](https://github.com/kburson/aitm/actions/runs/47305928489),
[Core CI](https://github.com/kburson/aitm/actions/runs/47305927914) and
[effort portability](https://github.com/kburson/aitm/actions/runs/47305927956)
passed. Trusted verification passed for artifact 15826112560 with
archive SHA-256 `03ca1877c5308afc945f621dccc9538da14328e9eebdb93d5f04d501f7e5d69a`.
