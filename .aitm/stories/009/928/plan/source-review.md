# Exact CLI anchor review and disposition

Independent and cross-provider reviews passed PR #929 exact tree
`a7078a6f450a76750d86aa7062c06a8ab5597037`. The delegated disposition
accepts that tree. Exact patch SHA-256
`5962630d34dc7d9ef9e688627f0d79c6f3ec339666da58057f35191d62c58533`.
All five routes retain exact anchor read and unsupported-state
outcomes. The five red/green tests assert the selected path and
error. Full local Core passed 1,932 cases with one host skip, and
the existing native C06 read/missing-file witness passed.

[Signed CI](https://github.com/kburson/aitm/actions/runs/47295831466)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47295831477)
passed. Five legacy rows retired.
