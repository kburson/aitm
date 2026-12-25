---
story: 1445
level: "xpr"
artifact_path: ".aitm/stories/014/1445/design/updates.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1445-design-xpr-01"
artifact_digest: "sha256:1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Kind: design  
Digest: `1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80`

Open findings: none

The design admits ten historical `core.story.updated` lines only after normal validation, and only when path, physical line, file story, envelope story, raw SHA-256, and the complete parsed envelope all match. The generic recorded-type set stays in place. A second fingerprint of that same pinned parse—sorted compact JSON, UTF-8, ASCII escaping, nonfinite numbers rejected—blocks a stale origin paired with modified in-memory data. Constants are derived from those lines. A miss keeps the opaque record and the required cutover blocker. Invalid envelopes still fail at the current validation boundary. The source blob keeps the original bytes. Order stays path then line. Each match is recorded once.

On pin `1ceffa1bd4215a40455e4c72bb43c75fa1520b32` the inventory is 9,801 records: 9,788 mapped and 13 opaque, with ten `unsupported-required-legacy-event` / cutover blockers and 52 issuance findings. Moving these ten yields 9,798 mapped events and the three #1158 witnesses, and removes those ten blockers. `9798 + 3 = 9801`. The 52 issuance findings and their reserved keys stay. Refreshed `2af5e83ba22aa8a71fa0b38cc234918b603f328b` still has the same ten digests, the same three witness digests, and the same blocker multiset, so the append-survival check agrees with keeping that pin as the sole reviewed set.

The known-event handoff stays inside the stated limit: account for the line, and leave state, clocks, identity issuance, links, estimates, ranks, and referenced files untouched. The supplied mapper takes state from other event types and reserves issuance from graduation events. Priority is the generic read the design accounts for. Acceptance requires the projection, alias, link, and reservation comparison, including refreshed planning, to show no other difference. `implementation_clock` stays absent on the #1440 and #1441 estimate lines and false on the other eight. Prediction, migration, historical repair, and closing #1402 stay outside this document.

This accepts the design text at the digest above.