# Codex author review of synthetic 910002

Reviewed cefec159c90944f6863cea0654e8423705509b17, tree ca30dd85a8b796c60bd77e8e55ececf5e5e49d4d against 8620726aa297177c963ebdc5da6d9f9e75466b2d. The baseline contains only the isolated configuration. The implementation delta against the pinned imported tool is in evidence/feature.diff.

* The CLI checks for one valid issue and requires both check and single before constructing a provider. The additional run_once guard covers accidental direct editing or writing use.
* The normal run path and its projection retry remain unchanged. Details go directly to one read-only comparison. This avoids a retry that could drop the check flag. Both groups are printed before the early return, using the already scoped native sets. Sorting by index 1 then 0 matches the underlying dependent, prerequisite pair and the displayed direction.
* Isolated tests cover unchanged stdout and stderr, a normal write path via spies, both directions, numeric ordering, invalid combinations, and no provider writes. The empty and mixed cases have explicit expected text. No issue, project, script or credential outside this disconnected fixture is needed.
* The staged checker went from failing the four details subcases to passing 19 tests. This author review does not establish installed verification, CI or independent acceptance. The copied tool dependencies retain pre-existing defaults. This fixture does not package or activate them for users.

No outstanding source finding within the approved delta.
