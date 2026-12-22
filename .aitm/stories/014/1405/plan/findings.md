# #1405 · [Spike] What prevents a moved base or revoked approval from landing a PR?

2026-12-22 UTC · Codex · Research only · [Issue](https://github.com/kburson/aitm/issues/1405)

**No qualifying path demonstrated.** Live introspection of MergePullRequestInput and EnqueuePullRequestInput exposes PR identity and expectedHeadOid, without an expected base. The trunk mergeQueue query returned null. RefUpdate has name, beforeOid, afterOid and force. UpdateRefsInput accepts repository and ref updates without a PR identity. Effective trunk rules require a PR and strict status checks, zero required approving reviews and no queue rule. The separate classic protection query returned 404. Do not infer an absence of rules.

For an unchanged candidate and independent changes of head, base, stop, approval, PR and CI, compare only equality conditions expressible in the inputs. Both models distinguish a changed head. The PR input distinguishes another PR but cannot directly condition on a moved base or stop. A ref transaction that includes a stop ref distinguishes changed base and stop but lacks an explicit PR identity. Neither modeled input independently binds current approval or CI. This is an input comparison, not a claim about all server enforcement.

The [prior controlled trials](../../../001/133/attachments/2026-11-11-merge-fence-design-evidence.md) actually observed a stale head refusal, moved base landing and stale target, head or stop rejection under conditional refs. The latter did not prove designated PR binding or writer isolation. #158 is completed research. #159 is closed as not planned. No new remote mutation was attempted.

Before building merge dispatch, require a disposable counterexample trial with two PRs for identical objects, distinct proof and write identities, invalidation of approval and CI, both stop orderings, moved refs and lost acknowledgements. A serialized writer would need enforceable exclusivity and ordering across all these inputs. Reject the route if any binding remains observational only. Preserve the current refusal until then.

## Reproduction and limits

Source 5a2b0f7897272eae3c89d2b16337d6c9d44b798f. Private installed Core and GitHub loaded before source fixtures. The launcher checked both imports. Project and rules observations are time-specific. The four offline probes each produced identical results twice. Shared controls passed 56 ordered effect, hosted housekeeping and broker cases plus 88 Project 24, live reader, host and projection cases. No hosted write test, product change or operational acceptance. Private probe SHA-256 99f3389596c123269c4ff2b5e85696301643589cc29bca4e6d8dc7df92d4b04b. Output SHA-256 2c8c625b77e7e21419e74ab05a2b4d4d25787e3741bf7db53af50bcffe5a670e.

Estimate is a two-hour research ceiling. Partial Actual coverage only. The four investigations overlapped within the 14:29–14:33 UTC observation window. Per-story engaged time and idle time are unknown. Do not sum that window or use it as an implementation estimate.

## Agent Cost

| Activity | Cached input | New input | Output | Billed USD |
|---|---:|---:|---:|---:|
| Codex research, partial | Unknown | Unknown | Unknown | Unknown |

Recorded by Codex for refinement. No delivery signoff or native Done claim.
