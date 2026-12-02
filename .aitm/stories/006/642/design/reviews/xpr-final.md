# Standalone Cross-Provider Design Re-Review: AITM #642 External Interface Adapters and Contract Tests

**Artifact SHA-256 (as supplied):** a1876f78d09dec791ccf7df7c334723ffbc273642a5a2dffc08e7eaac4154f1e

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`). I am the same independent Anthropic reviewer who requested revisions in the original round.

**Review type:** Declared standalone cross-provider design re-review. It is not native protocol attestation and not approval of any code.

**Scope and limits:** I reviewed the complete supplied text without running tools. I did not recompute the hash, resolve the baseline SHA or links, or check the 15/554 node counts or the #627 per-witness start distribution. This verdict applies to the text as supplied under the SHA above.

## Verdict: **ACCEPT**

All five prior blocking findings are resolved. I found no remaining concrete blocker that would let a plan built on this design materially violate an owner constraint. The non-blocking clarifications below can go into planning without a new design round.

## Dispositions of prior findings

| # | Prior finding | Disposition | Where resolved |
|---|---|---|---|
| 1 | Workflow, action and infrastructure boundaries were unbounded | **Resolved** | *Boundaries and ownership*, final paragraph:<br>• Every AITM-owned call in workflow shell, scripts or inline action code goes through a supported entry point that invokes a typed adapter.<br>• Each runner-owned or third-party mechanism is inventoried with a rationale and a proof owner.<br>• "A shell wrapper alone is insufficient."<br>• The executable allowlist is limited to typed adapter implementations and their internal executor.<br>• CI scans workflow and script call sites. |
| 2 | Test doubles could reach production, and selection could silently degrade guarantees | **Resolved** | *Boundaries and ownership*, first paragraph:<br>• Fakes, replays and faults are reachable "through test composition only".<br>• A missing required capability returns a typed refusal.<br>• Selection preserves confidentiality, locking, atomicity, confinement and containment "on every host", which is no longer limited to parity.<br>• The added trusted-base resolution rule makes this stronger for selector, verifier and custody/signing callers. |
| 3 | The aggregate Git budget was unenforceable | **Resolved** | *Decision* ¶2:<br>• Endpoint is defined as a named production-adapter witness, attributed across setup, call and teardown.<br>• Parameterization or splitting does not reset a witness's count.<br>• All lanes, including Git-version jobs, count toward the 100-start ceiling.<br>• Host and aggregate counts are published.<br>• An overage, observer failure or material accounting gap on a required lane fails qualification.<br>• The budget is enforced on each affected story candidate and verified on trunk after merge. |
| 4 | Fixture-only coverage could replace mandatory real-runtime evidence | **Resolved** | *Cutover* 4:<br>• Table proofs are required wherever the capability is supported.<br>• Existing proof counts only through the same production boundary with equivalent scope.<br>• Fixture-only limits are confined to optional or unsupported capabilities and to separately approved live GitHub, hosted Git or provider qualification.<br>• "A fixture limit never passes a required live qualification."<br><br>*Cutover* 1: "Only a successor using the actual runtime can replace a native interoperability witness."<br><br>*Git CLI* row: HTTPS and SSH transport evidence is separated from bare-remote evidence. |
| 5 | Thresholds and dispositions were unconstrained | **Resolved** | *Cutover* 1: four named dispositions, with categories assigned by what the test actually executes (integration for real runtime and packaging, unit for fully faked).<br><br>*Cutover* 4: unit floors and integration-ratio thresholds stay unchanged and are validated for each story. |

The two original non-blocking notes on plan-generation wording and provider-credential isolation are also addressed:
- *Cutover* 5 now says "Generate and publish…".
- The *External CLI* row now runs credentialed checks outside PR CI with explicit approval.

## Non-blocking clarifications for planning

1. **Ceiling wording.** *Decision* ¶2 still says "at most 100 … per host" and also counts all lanes in the 100-start suite-wide ceiling. The aggregate rule is the binding one, so the two sentences do not conflict. The plan should still state the aggregate as the control and treat "per host" as implied.

2. **Scope of the per-witness limit.** #627 recorded 35 starts across three witnesses on two hosts. That averages to more than 10 per witness once hosts are combined. So the "<10 per witness" limit can only match the current baseline if it applies per lane. The plan should state that scope, with the aggregate ceiling controlling cost across lanes, before it reports the baseline as compliant.

3. **"Optional" capabilities.** *Cutover* 4 lets fixture-only limits apply to optional capabilities. The plan's inventory should take optionality from platform policy or the table, not declare it per story. Otherwise a table proof could be made optional without review.

4. **Ratio feasibility.** Thresholds are fixed and checked on every story. If converting integration nodes to unit tests pushes the integration ratio toward its limit, that gate will block a story. The plan should forecast this from the step-1 dispositions and raise any infeasibility with the owner early, not discover it mid-migration.

5. **Blind-spot wording.** *Cutover* 3 says blind spots are "reported explicitly", while *Decision* ¶2 makes a material accounting gap a failure. The plan should treat that reporting as covering non-material gaps only.

## Traceability of owner constraints

| Owner constraint | Design location | Status |
|---|---|---|
| Review acceptance before planning | *Cutover* 5 ("Generate and publish … only after") | Met |
| Project P2, assigned `kburson` | *Cutover* 5 | Met |
| Common label | *Cutover* 5 (`external-interface-contracts`) | Met |
| ≤4 hours per implementation story | *Cutover* 5 (split work that cannot fit; waits tracked separately) | Met |
| Separate direct-to-trunk PR per story | *Cutover* 5; trusted-dependency ordering in *Boundaries* | Met |
| All external interactions through typed adapters | *Decision*; *Boundaries* (both paragraphs); *Cutover* 3 | Met |
| External-runtime tests assert only the adapter interaction | *Decision*; table; *Cutover* 1–2 | Met |
| Zero workflow Git starts | *Decision* ¶2; *Cutover* 3 | Met |
| <10 per named witness | *Decision* ¶2 | Met (see clarification 2) |
| 100-start suite-wide ceiling, including descendants and setup/teardown | *Decision* ¶2 | Met (see clarification 1) |
| No automated issue or PR creation by tests | *Runtime support* | Met |
| Preserve security, delivery gates, unit floors and integration ratios | *Boundaries*; *Cutover* 4–5 | Met |
| Linux/macOS native; Windows portable only | *Runtime support* | Met |
| C08, C24 and TIA as current native witnesses | *Decision* ¶2; *Git CLI* row | Met |
| Live GitHub target separately approved and currently unqualified | *Runtime support*; *Cutover* 4 | Met |

Verified by the author from the provider response: same Anthropic session as the original request for revisions, Claude Opus 5.5, high effort requested. Raw provider receipt SHA-256 `5a697842d4c514b57a33a20d7e64cd713e9bc3c535bf8716d005abf79a54fc88`.
