# Exact category checkout review and disposition

The initial candidate failed independent review by dropping a helper
still used by hosted category and Core source verification. The
corrected tree moves both callers to named checkout operations and
keeps raw native arguments within the adapter. Independent and
cross-provider re-review passed exact tree
`277e4b64f13bae379abda03b14bb85eed61d2995`. The delegated disposition
accepts that tree. Patch SHA-256
`cdd4b0f563aa1e4ee2569654ad673fd3c3dea972d8f072f7a0fe12b8157b2721`.

Core source identity and the hosted category matrix ran locally on the
corrected candidate. Native Linux checkout confirmed copied objects,
detached exact identity, and tracked-dirty refusal. All 22 focused
tests and [signed CI](https://github.com/kburson/aitm/actions/runs/47289060267)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47289060471)
passed. Four targeted legacy rows retired.
