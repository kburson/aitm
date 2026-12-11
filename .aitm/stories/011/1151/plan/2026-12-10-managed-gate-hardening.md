# #1151 Managed user-wait hardening

The independent post-CI review found that a second writer could acknowledge two failed callbacks through the public record path and seal Done. This candidate reserves managed forwarding and acknowledgment in the dispatcher. A declared observation cannot clear a managed intent. The verifier enforces the same relationship on replay. A pending original intent survives another process opening the recorder, and an unresolved notification or resume keeps primary work and Done blocked.

The installed Codex app-server fixture observed a real structured request, transferred the assignment in a new process, and resumed on the matching native acknowledgment. It rejected four independent writer attempts before the legitimate native acknowledgments and sealed eight events. This test used a scripted local model endpoint. All 878 Usage Effort tests passed.

All five prior #1148 and #1153 artifacts still verify against their independent producer checkpoints. The older gate events did not distinguish dispatcher ownership, so these artifacts remain historical evidence of transport. A prospective run with the new identities is required for production eligibility.

[Candidate commit](https://github.com/kburson/aitm/commit/6e431ad5d0879b81bc6e547bf9032b090e0b69cb) · [Fixture evidence](2026-12-10-managed-gate-hardening.json) · [Hosted candidate validation](https://github.com/kburson/aitm/actions/runs/48696691127).
