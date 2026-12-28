# #1455 disconnected proof

**Disconnected rerun passed on the locally installed fixes.** 28 December 2026, 14:41:56–15:02:14 UTC including recovery and repeats. Branch `story-1481-1482` at 3a38490ab, based on 7deb6c16e. All 328 installed Python modules matched the build source.

- #1481 from #1478 published a draft against the 5,522-commit copy in 3m51s. Both refs ad8d9f4. Setup took 1m03s separately.
- #1482 from #1479 moved the child from Dev to Review on the first attempt in 1m50s. The two path revisions changed during sync with identical content. All 19 Blocked-By tests passed. Verified delivery of cefec159 at 2af11473 on file Git.
- #1480 is closed. Separate pickup from the provisioned bootstrap fixture reached Dev at 188852a in 3m22s. The test verifier refused a wrong draft branch.
- Child 900002 recovered after interruption following two writes. Parent 900001 refused missing and stale child proof with no writes, then closed on valid proof. Independent readback verified Done, Closed, 14 checks, six writes, one audit commit each (a3e17288 and 9ea5d463), zero pending. Repeating both signoffs left the full simulated provider data and planning tip unchanged.
- 5,371 Core unit tests and 781 GitHub adapter tests passed.

These were separate disconnected fixtures using file Git, a simulated host and replayed review inputs. No automatic runtime discovery, live activation or real feature delivery claimed. Both fixes landed in [PR #1483](https://github.com/kburson/aitm/pull/1483).
