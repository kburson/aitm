# Inventory delivery and sign-off

**Linked PR [#700](https://github.com/kburson/aitm/pull/700).** Merged directly
to trunk as `240e322cfed39ee24fd82458b16e20e60876648c`. The ordered merge
parents match the accepted base `fc956f6194acba5db88828796286235606cdc582`
and head `9c97f302511122b191aff7e7f8bc5a5bcdf27917`. The landed tree
`91b91e8b53908318ca75e5f8e4e65e598321289a` matches both the independent
review and the signed tested merge `e29e2eba4d44c0ca082c9772f8e482526d9a1d01`.

The author signs off the inventory deliverable. It preserves all 570 requested
witness IDs and binds 972 source groups and 2,006 source anchors to their owning
stories and limitations. The reviews corrected fixture/live distinctions,
flag-led shell discovery, Makefile coverage, and false socket attribution.
Neither the implementation nor the test execution graph changed. This is a
static migration baseline. Dynamic calls and candidate allowlist entries need
proof in the owning stories.

Local macOS collected the Core and five non-Core profiles and passed the
standalone TIA witness. The intended category assignment has one preexisting
unlisted TIA ID, owned by #654. The Core integration run observed 11 passes,
one Linux-only skip and three packaging setup errors from a PyPI timeout.
The three packaging cases passed on a separate run using cached locked
dependencies. Linux Usage counts were projected from its pinned catalog
rather than collected on Linux in this story.

Authenticated PR and Core CI passed. The trusted verifier passed on the fourth
attempt after three intermittent GitHub read failures. The authenticated
trunk push collector passed on the exact merge. Attestation is a PR-only
job and was verified on the tested PR merge. Exact records are linked
below. Confidence is high in the pin, collected-node reconciliation, and the
classification forecast. The source scan deliberately leaves dynamic and
receiver-indirect cases as review inputs.

- [Inventory](https://github.com/kburson/aitm/blob/240e322cfed39ee24fd82458b16e20e60876648c/docs/architecture/external-interfaces/README.md)
- [Independent source review](../plan/source-review.md)
- [Trusted verifier receipt](trusted-verifier.json)
- [PR CI](https://github.com/kburson/aitm/actions/runs/46909183272)
- [Core CI](https://github.com/kburson/aitm/actions/runs/46909183252)
- [Trunk CI](https://github.com/kburson/aitm/actions/runs/46911419135)

Issue #645 is the next prerequisite consumer. Issue #642 remains in Dev for
the rollout.

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex author and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review and re-review | Unknown | Unknown | Unknown | Unknown | Unknown |

The published timestamps identify lifecycle changes and external CI receipts.
No story-bounded provider token or active-effort receipt was available for
billing attribution.
