# #866 delivery plan and checklist

- Closure owner: implementing Codex agent. Target: `trunk`. Initial base `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55`.
- Rank 115 and closed dependency #642 verified on GitHub. Native admission returned empty hold, infrastructure and queue. Authenticated observations published in `fca37bf4e93b804db9d4e7a0151243de43097598`.
- [x] Accept independently reviewed design and plan. [PASS](../design/reviews/independent-design-review.md).
- [ ] Extend receipt admission and attribution. Test exact occurrence, matching boundaries, duplicates, conflicts and historical compatibility.
- [ ] Compute and expose measured intervals and coverage. Test the 4-hour reference case and decimal variance, concurrent and overlapping waits, release and resume, incomplete evidence and independently verified cost.
- [ ] Add validated snapshot and HTML readout. Preserve rendering of earlier valid snapshots. Rebuild dashboard from a pinned planning tree and verify the user-facing case.
- [ ] Publish a draft PR, validate the exact head with local and hosted checks and trusted verifier, and obtain independent source review against passing CI.
- [ ] Re-run native admission, read back eligibility, merge, verify landed source and write signed retrospective. Apply Linked PR and Agent Cost table, close issue, set Done and verify both.
