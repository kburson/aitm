# Response to the first C70 source review

The previous shared controls used C64's modeled Git endpoints and populated the model's ref map to read a retained blob by object ID. They invoked the expansion service directly. The review identified both the transport limitation and the missing installed CLI proof.

The revised suite reuses C08's disposable Git topology, the independent C09 clone, C32's installed implementation binding, and C64's allocation, barrier and publication-ACK hooks. The shared expansion commands now run through the default Typer CLI and validate the typed CLI result, including the exit code. The competitor still uses the C21 ordinary graduation entry with typed empty activity observations. The scenario verifies the two clone Git directories and a distinct bare remote, reads the original retained request by its raw Git object ID, and independently observes the remote ref after the competing push, lost reply, convergence and stop. Shared failure observes the reserved pause and absence of a child after the CLI reports the induced construction error.

Retained evidence includes `real-shared-build.log`, `real-shared-race.log`, `source-review-fix-green.log` and `source-review-fix-affected.log`.
