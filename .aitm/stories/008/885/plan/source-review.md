# Exact qualification route review and disposition

PR #886. Base `e380685432f61848e1a0691d2e3443f2a7e49633`, head
`4e3fff8df2796dcf3f24adffa56d0f530695f331`, tree
`225ba1fc5a23af2cf92abc92412dcb0e31fd3c21`.

Independent and cross-provider source reviews passed. The delegated
disposition accepts that tree. Review fixes remove the duplicate
unobserved Windows test from qualification mode and require the
observed Windows receipt's exact SHA, calibration and one-to-nine
starts. Ordinary Windows smoke keeps its existing assertions. On macOS,
the observer uses the already calibrated executable and pins file
transport helpers. The two dispatch modes are mutually exclusive.

Routing simulations, YAML validation, exact-base guard and 60 focused
tests passed. [Signed candidate CI](https://github.com/kburson/aitm/actions/runs/47278271943)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47278271942)
passed. #694 and #885 still require fresh matched Linux and native
receipts. No native job ran as part of the PR.
