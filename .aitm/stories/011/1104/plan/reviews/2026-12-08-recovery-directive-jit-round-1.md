FAIL

The plan’s current-directive selection, C92 authority split, read-only journal rule, and #1103-before-#67 acceptance gates are testable. The additive Explain schema is not precise enough to accept.

- The backward-compatible Explain JSON field for ordered directive views has no field name. Positive rows name their contents, and emission is limited to “at least one applicable directive or one known directive hold,” but “directive hold” is undefined. An independent test cannot assert when the field appears for an unresolved configured slot, a disabled or incompatible declaration, a missing or bad blob, or a no-directive profile, nor which key stays absent on old profiles.
- `resolve_directive` is limited to typed registered directives, and a narrow type-only registry read is allowed, but that read is optional (“if needed”) and unnamed. The owned `registry.py` surface is therefore not a single registered lookup with a fixed no-enablement result.
