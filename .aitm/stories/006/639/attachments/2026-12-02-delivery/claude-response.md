# #639 review response

- B1: A different observed receipt must return stale, including when the environment directory and current identity match.
- B2: The registry and direct-URL cases each present a valid wheel followed by a hashless wheel. Single-wheel cases also cover an oversized and uppercase digest.
- B3: The successful copy stub creates the cached wheel on disk. Offline sync checks the copy, and the assertions require zero relocation/inventory calls, the environment receipt as the only write and the existing installer marker preserved.
- O1–8: Blocked early tool discovery, covered repository and subprocess exceptions, checked both interpreter exemption predicates and all write bits, asserted the receipt's serialized schema alias, used the manifest's source path property and narrowed tool-discovery patches to the call under test.
- O9: Provision imports fcntl itself and is supported on POSIX. The lock cases keep their direct POSIX assertions.
