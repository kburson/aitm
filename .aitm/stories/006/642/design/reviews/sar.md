# SAR of the external interface contract design

Verdict **ACCEPT** for the complete design at raw SHA-256 `4f3cc6899e6289bab35bc94398cf259520368fb2635320b6ec7191b6a98d9ddf`.

The OpenAI Codex SAR worker reread the full design in the same declared review session. Exact model and effort were unavailable. Review inputs included current trunk, platform support, and the #627 and #631 records. The independent builder check found no unresolved planning decisions after revision.

| Finding | Disposition |
| --- | --- |
| SAR-01. Preserve a focused signed offline `gh attestation verify` check. | Resolved. The GitHub REST boundary explicitly retains a real pinned verifier and signed fixture with explicit trust inputs. |
| SAR-02. Make Git budgets numeric and account for a real hook. | Resolved. The baseline, migration gate and subprocess boundary specify zero workflow starts, fewer than 10 per endpoint and at most 100 measured suite starts. Setup, teardown, descendants and the Git-triggered hook count. |
| SAR-03. Distinguish fixture qualification from required live GitHub work. | Resolved. Runtime qualification gives unavailable live checks a blocked prerequisite. Narrow adapter stories can deliver their verified fixture scope. |

The initial review requested revisions on raw digest `5c39be602cb8164c61550b01842146cbf4aae75797adcb7359592453b6c1c8fb`. The worker accepted the revised exact digest `5af27a4ba30fb89a2f8f4ae959c2ac7e5496d1e60420805548951c1170be4095` before SPR. The final reread accepted the digest above, which also separates file, HTTPS and SSH Git proof and preserves trusted CI provenance and signing restrictions. No required findings remain.

Assurance is declared session review. No native protocol or authenticated participant proof was produced.
