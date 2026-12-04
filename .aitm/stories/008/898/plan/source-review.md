# Exact common-directory review and disposition

PR #899, exact reviewed tree `3d03653ea199bc529b92c2856107e597713e4419`.
Independent source review and Claude cross-provider review passed.
The delegated disposition accepts the reviewed tree. The selected query
preserves one invocation, spelling and path bytes. The existing ref
adapter preserves validation before query. All 1,923 local Core tests
passed with one expected platform skip. Linux Git 2.51.2 exercised the
selected lookup from a linked checkout with an embedded path newline
and verified the journal path suffix.

[Signed candidate CI](https://github.com/kburson/aitm/actions/runs/47284364789)
and [exact Core CI](https://github.com/kburson/aitm/actions/runs/47284364294)
passed. The guard retires four Git rows.
