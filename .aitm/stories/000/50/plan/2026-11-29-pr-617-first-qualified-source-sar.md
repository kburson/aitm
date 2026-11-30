# Independent source SAR for #617

Grok 4.7 reviewed the complete exact candidate after readiness in one read-only call with zero tool calls. The submitted bytes and complete response match the transcript.

FAIL
PR #617
base: 1d2d69dc1eaae804dc644dbe57bd06571221fa49
head: 1b5f14086f4fb4ad1dcd430d437c6eb654a3512f
merge: f9e1e9d799a96a84880b907af885544aaf205fc4
tree: 946bfbdaf8c945c3ad5531e3de465631f8035ea0
ordered_parents: 1d2d69dc1eaae804dc644dbe57bd06571221fa49, 1b5f14086f4fb4ad1dcd430d437c6eb654a3512f

Delivered sign-off now appends one `core.action.pending` event per queued terminal action inside the C42 closeout batch, while `_replay` still keys that batch by event type and rejects it when `len(by_type) != len(batch)`. Two legal queued actions on the terminal state commit, then a lost acknowledgement can never rebuild: both events share `core.action.pending`, `SignoffRefused` is raised, and the story is already terminal. `test_c42` only adds `core.backlog.project` and widens the story-16 window from 7 to 8, so the hosted green run does not exercise this restart. The same predicate still treats the pending event as optional, so restart acceptance does not prove the terminal action intent remains in the batch.

That blocks the required failure and recovery contract. The runner’s verified-tip check, outside-lock dispatch from `sync`, `unbind`, and `reconcile_sync`, exact-key refusal, duplicate `ActionCompleted` short-circuit, and installed `aitm sync` / `aitm actions retry` no-op publication path are otherwise present and covered for a single local projection.

Rebuild `_replay` with a multiset that requires every delivered terminal `core.action.pending` payload, and add a lost-ack sign-off test with two queued actions.

REVIEW COMPLETE
