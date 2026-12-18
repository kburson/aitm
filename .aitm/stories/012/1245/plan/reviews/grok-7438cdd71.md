# #1245 · Grok 4.7 source review of 7438cdd71

Independent CLI review with grok-4.7-build. Session `01a28725-5783-72f1-8a64-125e288a709f`. Request SHA-256 `aceccfba6125a685490245e668726e46c9eaaa9966557c23100e2764f7986bdd`.

**ACCEPT.**

The three earlier adoption holes are closed in this diff, and the inline change does not show another blocking correctness defect.

- A manual bootstrap split keeps `from` as the original kind and adopts the header as the current kind only when `to` is `epic` and the header resolves to `epic`. Any other shape, including a second split or a `core.story.graduated` event, stays `legacy-kind-contradictory`.
- Zero offsets, including `+00:00`, keep their original spelling. Non-zero whole-second offsets convert only when `utcoffset()` is not `None`. Naive timestamps still fail.
- Rewind runs only for `core.state.entered` and `core.lifecycle.transitioned`. A terminal header with no such entry is refused, which matches a reducer that cannot start from a terminal state. Notes and `core.children.added` are not treated as that transition.
- `entry_reserved` holds a known plan-entry key for its owning parent, and holds it for every parent when ownership or the key is missing. The cutover fence uses the receipt’s pinned tip. Opaque `manual-planning` and `manual-checkpoint` rows stay witnesses, and `core.children.added` still yields `unpaired-parentage` when the child is absent.
