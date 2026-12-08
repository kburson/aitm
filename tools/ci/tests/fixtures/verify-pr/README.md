# Canonical PR verification fixtures

The exact public production bootstrap archive is from
[PR #107, run 42819951099 attempt 1](https://github.com/kburson/aitm/actions/runs/42819951099/attempts/1).
Its SHA-256 is `bd0e2e77ae36c181fc4492ff9876f7bff2deb5e623029f46359ebc2258b20bc6`.
It exercises real signature verification without pretending that a merged PR
is still open or that its diagnostic base contained delivered CI policy.

The proof archive and sanitized API snapshot are from open
[PR #108, run 42821747864 attempt 1](https://github.com/kburson/aitm/actions/runs/42821747864/attempts/1).
The raw archive SHA-256 is `2069dbd8a0f92f66c660bb7c901871e23ac8f5f6908b33f88c1e352ef01f30f3`.
The API snapshot retains public identifiers and the inputs checked by the
verifier. It omits unrelated response fields. Each endpoint exercised by the
paginated transport has a list of page documents. The pinned public trusted
root is used only for offline fixture verification. Production resolves
trusted roots independently through the pinned GitHub CLI.

`verified-claims.json` retains the certificate claims, statement subject and
timestamps consumed from the pinned GitHub CLI 2.97.0 verification of the
PR #108 fixture. Verifier policy tests inject those facts through the
attestation fake. The native contract verifies the signed PR #107 archive
with the public trusted root, checks the returned repository and run claims,
and rejects one modified subject with the same bundle. The PR #108 replay
checks canonical evidence selection and exact byte forwarding with fake
attestation results.
