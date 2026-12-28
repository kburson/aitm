# #639 behavior-focused provisioning unit coverage

**Base:** c8b149af. Frozen focused C34 test passes and covers 107/305 lines and 11/106 branch exits in Core verification/provision.py. Target at least 275 lines and 96 branch exits. Append three dedicated Core unit modules, whose existing autouse fixture rejects process and socket activity. Keep production source, existing integration witnesses, and Core directory classification. No real uv, Git, network, installed executable, or end-to-end provisioning.

| Failure mode | Observable outcome |
| --- | --- |
| Accept a malformed package source, unsupported wheel protocol, missing/corrupt artifact hash, or uncaptured editable path | TOML-driven admission refuses its specific mismatch. Valid pinned registry, URL, local wheel and workspace return the exact capture digests. |
| Lose capture applicability or use an unqualified tool | Reject before provisioning, or bind exact pinned tool versions and hashes returned by controlled discovery. |
| UV uses ambient state, a different interpreter or an incorrect offline flag | Stub observes exact isolated command, source directory, environment and status mapping while executing no process. |
| Accept mutable, hardlinked, incomplete or escaping environment | Private test input or synthetic metadata yields refusal. Valid files, modes, paths and pinned interpreter yield independently hashed inventory. |
| Copy, seal or relocate the wrong cache | Compare exact artifact and receipt identities, benign in-tree links, and relocation/copy readback. Invalid destinations and drift cause refusal or cleanup. |
| Report ready on stale receipt, changed capture or corrupt inventory | Return stale or unavailable. Mutate capture at actual readback, sync, or inventory boundary. No wrong state is published. |
| Try to build offline without verified installer bytes, or reuse an incorrect environment | Exact cache hit has no sync; missing or corrupted offline cache refuses; valid copy runs the isolated stub; errors clean only the candidate. |
| Publish a receipt too early or authorize a failed optional cache | Inspect exact receipt and path state. The optional installer marker is absent or unchanged, and the accepted environment and receipt remain ready. |

Check the plan independently before edits. Keep declarations and receipts typed, use read-only fixture literals and function-local mutable fakes, and observe state and returned receipts rather than generic call counts. Verify with the frozen C34 node plus only the three new provisioning unit modules, branch coverage scoped to provision.py, fair mutation controls in scratch, Ruff, and refreshed HTML.
