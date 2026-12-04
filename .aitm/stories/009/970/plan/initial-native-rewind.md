# Initial report push candidate native rewind check

PR #1005 initial exact head `da81c04a73162cf4e21dbdf2152411685219b08d`
failed independent review. On a disposable file remote, the expected-tip
lease correctly refused the first candidate after planning rewound. The
next report fetch used the same selected private ref. Native Git returned
a non-fast-forward refusal, left the ref at the previous tip, and blocked
subsequent attempts from reading the winner.

A separate network-disabled Linux reproduction confirmed the same behavior
on Git 2.43.0 and 2.51.2. Existing fake coverage permitted the private update
and missed the native failure. Candidate acceptance requires preserving
named-origin transport, proving the scoped private rewind readback with
native Git, and redoing independent, cross-provider and exact Linux checks
on the corrected tree.
