---
{"schema":"aitm.doc/v1","role":"design","story":1491,"title":"Preview Blocked-By changes for one issue"}
---
Use --check --details single ISSUE to inspect the selected issue's prerequisites without writes. On supported legacy input, report the existing sync's planned GitHub additions and removals for that issue. On aitm.story/v1 JSON frontmatter, print the exact label "GitHub compared with planning" and compare directly. For the selected issue, let P be its recorded blocked-by numbers and G its current GitHub prerequisite numbers. Add lists P minus G. Remove lists G minus P. Ignore every other issue and every other field. This comparison does not predict a sync. Keep legacy writers disabled and never invent a baseline.

Always print both groups as "Add: #2, #10" and "Remove: (none)" using ascending numeric order, (none) for either empty group, and no unchanged numbers or unrelated edges. Reject every other --details combination before comparison or sync with a nonzero exit. Preserve existing invocations, default output, exit behavior and sync logic. Reject malformed or incomplete input without writing.

One required child covers the preview, documentation and tests. Accept only after its tests, reviewed PR, CI, merge and published AITM delivery are verified. No other dependencies or features.
