# Provider blob-write review and disposition

Independent and cross-provider review passed exact tree
`7dc525e7b6eaab4f2239996da6083f58e17f08c3`. The delegated disposition
accepts this tree. Binary patch SHA-256
`e539f0d61e752bcd0309cce4b28683ee18f99d28ae263964b087b50a413be7be`.

Both routes call the selected repository with unchanged serialized
bytes. CAS and retry handling stay in the providers. Exact-base
guard retired two Git fingerprints, and all 90 focused contract and
custody tests passed. Full local Core recorded 1,934 passes and one
expected host skip. A disposable Linux ARM container with Git 2.39.5
and Python 3.13.9 verified 41 exact bytes and independently calculated
blob identities in SHA-1 and SHA-256 repositories.

[Signed Linux CI](https://github.com/kburson/aitm/actions/runs/47299454158)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47299454103)
passed. Trusted verifier result pass, artifact 15822863235, archive SHA-256
`2b05b63d05aadfb87fe00e65bc897c339524f5f4849e5ebf936d79f4d4f6fb84`.
