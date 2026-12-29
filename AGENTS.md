# Working in this repository

Use the installed `aitm` command for story management and delivery in every checkout.
Before story work, read [the agent workflow](docs/agent-workflow.md) and inspect the
story with `aitm --json show` using the shared Git directory's store anchor.
Use `--refresh` for current status. For an offline or strictly read-only request,
omit it and report the pinned revision and freshness limits.

Follow the committed workflow, dependency order and accepted scope. Start implementation
only after AITM confirms pickup into Dev. Keep planning writes in AITM and hosted actions
in the authorized operator session. Stop on missing authority, drift or uncertain effects.
Preserve independent reviews, tests and merge evidence. Agents sign off on delivered
work and verify housekeeping. The user accepts releases.
