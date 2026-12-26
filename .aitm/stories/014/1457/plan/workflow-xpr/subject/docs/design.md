---
{"schema":"aitm.doc/v1","role":"design","story":900001,"title":"Review Blocked-By changes for one issue"}
---
An operator checking one issue needs to see exactly which prerequisites a sync would add and remove. Offer an explicit detail flag on the existing single-issue check. Show separate added and removed issue numbers in ascending order, with an explicit empty result in either group. Reuse the existing comparison and stop before any mutation. Preserve ordinary check output, exit behavior and sync behavior. Reject the flag outside a single-issue check before any effect.

One required child covers the output and isolated tests. The parent accepts that child once the tests demonstrate additions, removals, no change, unchanged defaults and no writes. No other descendants or dependencies. No repair, sync logic changes or additional feature. This document is a disconnected rehearsal input only.

The parent additionally requires tests for ascending numbers in each group, an explicit empty marker on either or both sides, unchanged sync and exit behavior for existing invocations, and unsuccessful exit for an out-of-scope detail flag before comparison output, sync or any write.

For that single child, acceptance also requires tests proving ascending numbers in each group, explicit empty markers on either or both sides, unchanged sync behavior and exit behavior for existing invocations, and unsuccessful exit on misuse of the detail flag before comparison output, sync, or any write.
