# #1347 · Installed executables work, but this checkout has no active binding

The PATH launcher points to build 0edce47af26f6db957664cc97a36cd3062af9ca2. The private build matching reviewed trunk is f4c112179b6a5473460eebf70ea1cb101ddcd45f, 64 commits later. Both identify Core as 0.1.0 and GitHub as 0.2.0. Package versions alone cannot distinguish these builds. Each set of six wheel hashes matched its records. All 372 and 391 installed AITM Python files respectively matched their installation RECORD hashes. These are consistency checks, not a trust-chain audit.

## Reproduction

1. Resolve the PATH launcher and the separate private executable. Inspect their interpreter metadata and compare wheels with the original checksums and [integrated manifest](../../../012/1249/retro/integrated.json).
2. From unchanged trunk run each executable with --json doctor, list and show 1239. Both reported installation authority unavailable and required a trusted anchor for reads. No project installation or anchor was present in the Git common directory.
3. For each build, initialize an empty local Git repository with an initial trunk commit. Supply the c11 review-policy fixture and the default c49 workflow explicitly, commit the generated settings in that fixture and repeat init. Both returned pending then completed. Doctor, draft, graduation, list, show and explain succeeded. Each issued local story 1 and correctly reported 1239 absent.
4. Without an explicit workflow, the PATH build refused the review-policy-only test. The newer executable accepted the review policy alone, generated an advisory local configuration and passed doctor after activation. Omitting both inputs failed. Copying just the project's committed configuration to a separate repository left its planning history unverified.

## Decision

Use the reviewed build by explicit identity in further disposable work. Changing PATH alone would leave the project unbound. The existing hosted configuration expects a particular planning history and GitHub namespace. Do not initialize it as an empty local project. No installed package, hook or project configuration was changed in the real repository.

[Shared evidence and cost](../../1350/retro/execution.md)
