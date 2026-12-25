# #1445 design for review · Preserve ten historical updates

The v0 importer should recognize ten manual bookkeeping entries as evidence. A successful match means only that the importer can account for that historical line. It gives no authority to change state, start a clock, issue an identity, update a link, estimate or rank, or open a referenced file.

## Boundary and evidence

On trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97, inventory_v0 reads exact Git blobs and hashes each nonblank line including its terminator. In packages/aitm-core/src/aitm_core/migration/v0.py, _normalize accepts these envelopes and preserves origin and provenance. map_v0 then diverts every unrecognized core type to opaque evidence with a required cutover blocker. The first failure is #1238 line 3. Keep this default.

Use planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 as the sole source for the reviewed set. Each path is .aitm/stories/<three-digit thousands bucket>/<story>/events.jsonl. The following SHA-256 values bind the complete original line, including narrative text, actor, timestamp and nested values.

| Story | Line | Meaning | Raw SHA-256 |
|---|---:|---|---|
| 1238 | 3 | SDK scope | e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5 |
| 1402 | 16 | Coordination checkpoint | 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0 |
| 1438 | 3 | CLI scope | bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d |
| 1439 | 3 | Prerequisite and attachment revision | 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3 |
| 1440 | 3 | Rank from null | e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a |
| 1440 | 11 | Estimate and revision | 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72 |
| 1441 | 3 | Rank from null | 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f |
| 1441 | 8 | Estimate and revision | ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0 |
| 1442 | 3 | Rank from null | d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a |
| 1442 | 8 | Estimate and revision | 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851 |

All ten use v0, core.story.updated, a Codex agent, manual-bootstrap and runtime_transition false. The estimate entries on #1440 and #1441 omit implementation_clock. The other eight carry false. Preserve absence exactly. #1439 describes two attachments and #1438 as a prerequisite. No dependency operation follows. The #1402 checkpoint explicitly retains Dev.

## Decision

Keep the generic type set unchanged. At the classification boundary after normal validation, use a pure predicate of the inventory record for this one type. Require the reviewed path, physical line, matching file and envelope story, raw digest and complete parsed envelope. Bind parsed content independently with a second fingerprint derived from that same pinned line using sorted compact JSON in UTF-8 with ASCII escaping and no nonfinite numbers. This prevents a stale origin attached to modified in-memory data from passing. Derive constants offline during implementation. No runtime Git lookup, user override, current-tip equality or external manifest. Exact occurrences survive unrelated appends. Reformatting, relocation or a new occurrence requires fresh consideration.

On match use the existing known-event path once, retaining the normalized event, path-line-digest identity and path/line ordering. Preserve the original bytes in the immutable source blob, never reconstruct them from JSON. On mismatch retain the same opaque record and required blocker. Earlier invalid input continues to fail at its existing validation boundary. No special case for declarations. No new command, schema, writer or apply operation.

The mapper also feeds migration preview and apply. Keep all independent gates intact. In particular, generic priority inference can read data from any mapped event. None of these ten contains priority. State and issuance depend on other event types. Prove unchanged projections, aliases, links and reservations by comparison, including against refreshed planning. Stop on any unrelated difference or uncertain interpretation.

## Acceptance

On the pin, move exactly ten of 9,801 records from opaque to mapped, yielding 9,798 mapped and only the three #1158 witnesses opaque. Remove only the corresponding ten cutover blockers. Keep all 52 unresolved issuance findings and their reserved keys. Repeat deterministically, refuse malformed and unknown required inputs, and demonstrate zero remote effects. Prediction availability is a separate observation. No migration, historical correction, adoption credit or further story is authorized.
