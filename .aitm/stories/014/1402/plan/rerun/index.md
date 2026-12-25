# #1402 disconnected rerun · 25 December 2026

[Design](../../design/rerun.md) · [Execution plan](../rerun.md) · [Recovery contract](../2026-12-25-recovery.md)

Owner selected Codex (OpenAI, GPT-6, effort unknown) to author and respond and independent Grok CLI 1.0.112 (xAI grok-4.7, high) for each formal XPR. Separate fresh sessions, no tools, memory, web or delegation. One initial attempt and at most one recovery per review, 20 rounds each. Manual assurance under the [direct process](../../../1449/plan/direct-review.md) supersedes the broker prerequisite for this work. No native receipt. Model usage is provider reported, effort is a CLI selection without independent attestation. Raw transport IDs and logs stay private. Requests contain the exact targets. Portable bundles normalize decisions and use public aliases.
- [design verdict](../../design/reviews/1402-design-xpr-20261225T0845Z-a/reviewer-response-2.md) · [validation](../../design/reviews/1402-design-xpr-20261225T0845Z-a/validation.txt)
- [plan verdict](../../plan/reviews/1402-plan-xpr-20261225T0845Z-a/reviewer-response-3.md) · [validation](../../plan/reviews/1402-plan-xpr-20261225T0845Z-a/validation.txt)
- [m1 verdict](../../plan/reviews/1402-m1-xpr-20261225T0845Z-a/reviewer-response-1.md) · [validation](../../plan/reviews/1402-m1-xpr-20261225T0845Z-a/validation.txt)
- [m2 verdict](../../plan/reviews/1402-m2-xpr-20261225T0845Z-a/reviewer-response-1.md) · [validation](../../plan/reviews/1402-m2-xpr-20261225T0845Z-a/validation.txt)
- [m3 verdict](../../plan/reviews/1402-m3-xpr-20261225T0845Z-a/reviewer-response-1.md) · [validation](../../plan/reviews/1402-m3-xpr-20261225T0845Z-a/validation.txt)

## Cumulative results

All five direct reviews accepted the exact targets above. Codex verified the request and reply hashes against private CLI records, distinct session IDs and reported model, then replayed each portable bundle using the selected Core installation. The provider reports grok-4.7-build. The common timestamp in folder aliases denotes the start of this assessment. Individual start and end files record actual round times. CLI startup warnings concerned local plugin compatibility and telemetry. All recorded exchanges completed. Reviewers evaluated submitted text without tools. Local verification supplies digest checks. No broker, native identity attestation, automated release or closure.

| Stage | Two fresh trials each | Result per trial |
|---|---|---|
| [M1 history](m1/packet.md) | M1 | Stale refused, ten restored, all 48 additions mapped, 52 reservations preserved, unknown required held |
| [M2 parent](m2/packet.md) | M1 + M2 | One synthetic POST, one issue, no resend, one signed current acknowledgement and stale hold |
| [M3 child](m3/packet.md) | M1 + M2 + M3 | One simulated SET, exit 75, observed recovery and post-publication confirmation, zero SETs and claims on correct copy |

The [expanded reports](reports/README.md) reconstruct the historical and refreshed CLI outputs byte for byte. The two digests matched all 24 explicit scans across six M1 trials. Four independent M2 stores each passed. Two M3 repairs and two no-op controls used isolated copies of the original child. All earlier runs were repeated on the same noneditable installation. Recovery timings and effect traces are in the individual packets. An initial setup refusal due to a missing local trunk ref is documented in M1.

Scope ends here. Keep #1402 open in Dev and #1260 blocked. The checked-in qualifier still selects its older fixed pins. The refreshed input predates these evidence commits. No hosted read or write, resource provisioning, live authorization, real concurrency guarantee, migration apply, PR, lifecycle update or adoption credit. Future work needs separate owner direction. These observations cover synthetic transport on a cooperative Mac and a manually selected build.

[Review and verification scripts](method/README.md) · [Final milestone evidence commit](https://github.com/kburson/aitm/commit/04a703811eb53dfc35ba5949bb7217ca4bab5a09). Elapsed assessment window 08:45–09:29 UTC including review waits. The observed durations below do not establish active effort.

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 256380 | 8832 | 12708 | 23637 | 0.05836236 | unknown |
| Grok 4.7 High design round 2 | 158137 | 8832 | 39081 | 13190 | 0.05498412 | unknown |
| Grok 4.7 High plan round 1 | 188990 | 8832 | 13802 | 17835 | 0.0472702 | unknown |
| Grok 4.7 High plan round 2 | 184962 | 22528 | 22361 | 16304 | 0.0522954 | unknown |
| Grok 4.7 High plan round 3 | 111070 | 44800 | 22428 | 8826 | 0.04087208 | unknown |
| Grok 4.7 High m1 round 1 | 337239 | 8832 | 24326 | 26875 | 0.07286812 | unknown |
| Grok 4.7 High m2 round 1 | 216706 | 8832 | 32317 | 21337 | 0.06700448 | unknown |
| Grok 4.7 High m3 round 1 | 223241 | 8832 | 41139 | 18472 | 0.06715884 | unknown |
| Known subtotal | 1676725 | 120320 | 208162 | 146476 | 0.46081560 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.
