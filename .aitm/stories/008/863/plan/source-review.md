# Independent source acceptance

- Base `aff40ab793dc529d40419fa0d5c08b85fb60c78c`
- Head `2f88bc08be813ecc296feeef7ec0448413f697ac`
- Reviewed tree `6ab46e1e9640d7efcac4261980a90ac66973e29f`
- Tested merge `16d4c355f1db8de0f353f069dee11d3a393c3c33`

The independent reviewer checked the exact source and passed six focused
native tests. Both fixtures returned byte-identical Git index stage-zero
facts, the accepted blob and the dirty worktree path. Both native ref
transactions and worktree discovery remained. Apple Git 2.54.0 Trace2
recorded six and five starts on base and candidate. The removed operation
was the fixture's hard reset. Apple process-tree coverage remains incomplete.

Calibrated Linux Git 2.43.0 measured six and five starts on exact base and
candidate. Candidate receipt SHA-256
`1bc9f62aab574f5e96bcc10e96fd8ef41b9ff5774d8e1e1e361711e87f1b6b01`.

Claude Sonnet 5.5 also passed review of the provided exact diff and
supporting source excerpts in session `1a82f37f-6f24-41dd-888d-36448f6e6b53`.
The independent native index readback covered the excerpt review's
observation that the measured test checks index preservation by bytes.

The [signed candidate job](https://github.com/kburson/aitm/actions/runs/47251099016/attempts/1) and [Core candidate run](https://github.com/kburson/aitm/actions/runs/47251099015)
passed. The trusted verifier passed with receipt SHA-256
`20feb1999ea4c47bb71d5c71f4569db0c1bfeb18510b6ca62371f7ee1d16f281`.
