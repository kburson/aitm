**ACCEPT**

Head `17bd2d0e3dc841df8a728096de2474978027ab92` · tree `a52f7f12bcb637fe1922be7481c127f505f31912` · base `4637c7bc4823aa4efb53e85f288c3e26159f8a97`

Open findings: none

The diff stays on the accepted boundary. Production code changes only `packages/aitm-core/src/aitm_core/migration/v0.py`. `_RECORDED_CORE_TYPES` is unchanged. After `_normalize`, a record joins the existing known path only when its type is `core.story.updated` and `(path, file story, physical line, raw SHA-256, envelope SHA-256)` is one of the ten pinned tuples. The envelope digest is sorted compact JSON, UTF-8, ASCII-escaped, with nonfinite numbers rejected. Serialization failure returns false, so the occurrence stays opaque with `unsupported-required-legacy-event`. Raw source bytes are not rebuilt. No command, schema, writer, declaration override, or apply path is added.

All ten raw digests and paths match the design pin, including `.aitm/stories/012/1238/events.jsonl` and the `014` paths. The “thousands” label is the clarified typo; these literals are the bound locations. Envelope story must equal file story. The #1440 and #1441 estimate rows still omit `implementation_clock`; the other eight still carry false. None of the ten carries `priority`. #1439 keeps its prerequisite and two attachments on the event only. The positive test repeats `map_v0` and, with events cleared, matches a header-only control, so state, priority, links, parentage, aliases, and reservations do not move.

Negative coverage matches the plan: unknown `core.unknown-required`, malformed estimate, extra priority, changed provenance, stale digest with altered parsed data, changed whitespace, a following duplicate, nonfinite content, a relocated path, and `v: true` still failing as `unresolved-legacy-envelope`. A second copy does not consume the original line.

Pinned replay moves `1ceffa1bd` from 9,788 mapped, 13 opaque, and 62 blockers to 9,798, 3, and 52. Issuance reservations stay 52. The same ten-event delta holds on `2af5e83` (9,821 mapped), `ec7db38`, and `51486a8`. The three #1158 witnesses remain the only opaque records. Reported Core CI, signed verification, and adjacent integration checks passed. The run is dry-run only, with no remote effect in the reviewed delta.