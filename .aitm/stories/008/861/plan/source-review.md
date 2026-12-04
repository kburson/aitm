# Independent source acceptance

- Base `0dd69077c7d9da3914bbf8e597e9d58dda757e9a`
- Head `92ca9244076d1bc977720770a59f09c603b2a962`
- Reviewed tree `4d1cd5ae0cf5ae0e49f0ddbf8bbe969d9a2a0f43`
- Tested merge `eede80a21643a05c4b49a04bf18db32dac3a53b7`

The independent source reviewer passed the exact candidate, 55 focused tests,
native G02 and C11, and the exact-base external-call guard. A separate native
comparison of the old and new ref creation on Apple Git 2.54.0 and Homebrew
Git 2.42.1, with SHA-1 and SHA-256 stores, agreed on exit codes and retained ref
states in 32 pairings covering absent, existing, packed, symbolic, dangling
and conflicting refs. Git can add a prepare prefix to a transaction failure.
Bootstrap continues to classify failures through GitCommandError.

Cross-provider excerpt review passed for expected absence, gate ordering,
literal selection and retry policy. Its session `702cdc85-70ea-4c8f-bc0c-5df5350a5e6b`
used Claude Sonnet 5.5. That review inspected provided excerpts. The
independent source reviewer checked the actual tree and ran the tests.

The [signed candidate run](https://github.com/kburson/aitm/actions/runs/47249954867/attempts/1) and [Core candidate run](https://github.com/kburson/aitm/actions/runs/47249954908)
passed. The trusted verifier used the exact reviewed tree for the guard
policy change and returned PASS. Receipt SHA-256
`6e97d592b10ddff31f992669486d43e67cce96a3976705cd21464467b846552d`.
