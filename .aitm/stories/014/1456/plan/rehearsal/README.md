# Replay on isolated copies

Use a private macOS scratch directory two levels under review beside the verified #1402 M1 build (1402-rerun-de361838e). Set up a full input.bundle containing exactly the two refs in pins. Verify remote readbacks before capture, or export the pinned SHA values into temporary local refs in a separate clone. Work only from the scratch directory. Keep original clones, private state, authorizations and transport logs separate. Never run the drivers inside a live checkout. No original authority is included.

Run bash safe init, bash safe census and bash safe prepare in order, then bash safe authority and bash safe preview. Compare census data to observations. Confirm the approval is synthetic. Both declaration commits are created locally. Their timestamps and hence commit IDs can vary between independent runs. Compare exact predictions within the same pair.

Run bash safe run once. It uses sequential A and B by default. For this measurement B was renamed Btrial before the A driver entered the B loop, then launched concurrently by independent-B. Its hook and file remote remained B.git. The original controller stopped after A replay at the absent B directory. There was no second B invocation. Btrial returned to B after its replay. The concurrent run differs only in directory and scheduling.

Run bash safe probes, then bash safe finalcheck. Compare all reported counts, refusal outcomes and manifests. The disconnected copy uses actual installed Core with network denial, no credential material and local file-only Git. A second invocation after a rejection is valid only after positive proof that the receiver rejected the first and the remote is unchanged. Never repeat a send on uncertainty.

For the separate read-only graph comparison, use the supplied remote.graph snapshot and bash safe compare. Snapshot captured by GitHub GraphQL at 19:12 UTC after pinning. Query parent and blockedBy(first:100) with totalCount per story, rejecting truncation. This is an observation over multiple reads without a freeze. No change was made to GitHub relationships for this comparison.
