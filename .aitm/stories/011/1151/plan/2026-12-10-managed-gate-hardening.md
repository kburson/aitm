# #1151 Managed user-wait hardening

The independent post-CI review found that a second writer could acknowledge two failed callbacks through the public record path and seal Done. This candidate reserves managed forwarding and acknowledgment in the dispatcher. A declared observation cannot clear a managed intent. The verifier enforces the same relationship on replay. A pending original intent survives another process opening the recorder, and an unresolved notification or resume keeps primary work and Done blocked.

The installed Codex app-server fixture observed a real structured request, transferred the assignment in a new process, and resumed on the matching native acknowledgment. It rejected four independent writer attempts before the legitimate native acknowledgments and sealed eight events. This test used a scripted local model endpoint. All 877 Usage Effort tests passed.

The prior #1153 pilot remains historical. Its recorder format did not distinguish ownership of user-gate acknowledgments and the revised verifier refuses those original bytes. A fresh prospective run is required for production eligibility.

[Candidate commit](https://github.com/kburson/aitm/commit/ae7e434a4d618f6a183baacefbcbdd715ac34fb9) · [Fixture evidence](2026-12-10-managed-gate-hardening.json) · [Hosted candidate validation](https://github.com/kburson/aitm/actions/runs/48696400469).
