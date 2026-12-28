# #1445 · Source SAR · round 1

25 December 2026 UTC. Codex GPT-6 author self-assessment, effort setting unknown. No independent approval claimed. Review PR #1450 at 17bd2d0e3dc841df8a728096de2474978027ab92 against 4637c7bc4823aa4efb53e85f288c3e26159f8a97. Tree a52f7f12bcb637fe1922be7481c127f505f31912. Inputs include candidate.diff, the accepted design and plan, test results and the three installed comparisons in the delivery record.

Check the location and line-ending boundary, parsed-content drift, type handling, duplicate occurrences and projection effects. The raw digest binds exact line bytes and the separate envelope check catches altered objects with a stale digest. The immutable tuples use the actual Git paths. The wording about bucket size in the design would give the wrong location if interpreted as a formula. This was resolved before the patch by verifying each path against the pinned Git tree. The type set and ordering are unchanged. A new line with identical content has a different occurrence and remains blocked. The normalizer still rejects invalid v0 and the additional predicate refuses serialization errors.

The 12 added unit cases cover all original lines, changed data, malformed provenance flags, unrelated required types, copied or relocated records, whitespace, nonfinite input and bad envelopes. Full model comparison checks story projections, links, aliases and every earlier record. No other mapping difference appeared. No authority or provider dependency added.

Decision ACCEPT for self-assessment. No open findings. Independent Grok XPR and verified CI remain mandatory.
