# Independent review findings on the terminal pin

The initial exact source review returned FAIL for d30c315af78c8636bbb96860c6ec5549398883a1. It read all four supplied source slices and identified two sign-off handling concerns. That review and its source manifest are retained.

The full old authorizer's final return combined the scoped owner check with the requirement being absent. Setting recovery-terminal-source-changed therefore denied the write even in the old revision. The replacement returns the registered denial directly from the pin-drift branch. A real in-memory backend exercises source, retrospective and holder drift. The tests assert denial before any terminal journal, retrospective or receipt write. The old-source countercheck confirms those three direct denial branches also blocked the write before the replacement.

The generic planning-conflict concern reproduced on the old source. Both a pre-authorization read-set conflict and an independent planning CAS conflict lost their actual classification at the public sign-off boundary. The replacement preserves the backend's read-set-changed and snapshot-changed evidence. A positively proposed pinned request remains ineligible for automatic retry, preventing a later read from silently assembling an unpinned close. The native sign-off response reserves recovery-terminal-source-changed for an observed checkpoint denial and returns conflict for that exact cause.

The final candidate is 3c2be4a48265e45597eb0385fd4b259838457948 with source tree 4f2ffe3e785bacf7308143d0e1813a8f10d1a560. The packet includes the complete final authorizer and caller, the old-source regression disposition, and exact frozen verification.
