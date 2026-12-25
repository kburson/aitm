# Peer-review tool · recovery and improvement designs

Product direction for future review · no implementation, repository move or new story authorized. [AITM product theme](2026-12-25-composable-sdlc.md)

## Immediate operational rule

Require a distinct Grok XPR for every story design, every implementation plan and every pull request. Record design and plan acceptance before implementation. Before merging, verify that the Grok acceptance names the exact PR head, the author and reviewer are distinct, no findings remain open, and required CI and other independent reviews still pass. Changed content or head requires renewed review. A review may run at most 20 rounds. Acceptance closes that review. A new review gets its own limit.

The installed tool requires an authenticated project-local broker even with manual transport. On 25 December both working trees reported unavailable primary authority and offline broker status. Direct Grok or Claude consultations provide advice only. Never manufacture a receipt. Recover the supported service before relying on XPR. Preserve registrations, inventory active and unresolved work, verify the intended primary and runtime, and use the documented owner-controlled activation process. Do not silently activate a new primary or discard existing reviews to unblock a merge.

## Small independently demonstrable improvements

| Increment | Design | Proof |
|---|---|---|
| Diagnose | One read-only check returns the selected installation, compatibility, primary identity, broker health, active reviews and a specific recovery action. Distinguish missing authority from an unreachable service | A healthy fixture and two broken fixtures return distinct outcomes. No activation or write occurs |
| Recover | Keep the immutable review identity, provider session binding, artifact digest and last acknowledged turn in a durable journal. Resume with authenticated readback | Interrupt after submission and recover the same turn once. A foreign or stale session must hold |
| Compose | Separate prepare, request, receive, resolve, verify and publish operations. Provider adapters handle transport. AITM consumes a versioned verdict and evidence reference | Replay one pinned review without a duplicate request. Replace transport in an isolated test without changing verdict rules |
| Enforce | A pure gate checks artifact kind, exact revision, independent Grok identity, open findings, accepted decision and receipt authenticity through verified inputs | A plan receipt cannot approve a PR. A changed head, substituted reviewer, missing receipt or advisory response must hold |
| Maintain | Preserve the current repository and history. Pin reproducible release inputs, schema compatibility cases, upgrade recovery and rollback evidence. Evaluate maintainership and repository location separately | Install side by side, read an older receipt, resume an interrupted review on its compatible path, demonstrate rollback and retain an audit trail |

Measure time to diagnose and resume, duplicate requests, stale receipts rejected, review rounds, active time versus wait, and known provider costs. Keep secrets and raw provider session identifiers out of published evidence. Start with one real design review through the recovered tool before expanding integrations. The tool redesign is deferred. The current Grok XPR requirement remains in effect.
