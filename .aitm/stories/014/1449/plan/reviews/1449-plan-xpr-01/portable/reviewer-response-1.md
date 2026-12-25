---
story: 1449
level: "xpr"
artifact_path: ".aitm/stories/014/1449/plan/repair.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1449-plan-xpr-01"
artifact_digest: "sha256:6818f793cc79f3dbb23a60a8dd6ff17cc9b53ef99835c7aa0ad77ac2475a4923"
finding_ids: []
---
## Decision

accepted

## Original response

#1449 plan XPR, round 1

**ACCEPT**

Kind: implementation plan  
Digest: `6818f793cc79f3dbb23a60a8dd6ff17cc9b53ef99835c7aa0ad77ac2475a4923`  
Reviewer: Grok 4.7 High. Author and responder: Codex. Plan only.

Findings: none

Reviewed the delimited plan body named by that digest.

The plan matches the design and the intake story for one isolated Status repair.

It pins trunk `015952247f60df364ec27e60d2c59425c1088642`, preserves the installed `Live.prepare_send` hold, keeps live actions, new receipts, extra fields, and closure of #1402 out of scope, and stops at four agent-hours. Code waits on separate Grok 4.7 High acceptances of the exact design and this plan, plus remote evidence readback. The later PR-head gate includes workflow routing. #1402 stays open.

The red file `packages/aitm-github/tests/test_status_repair.py` covers zero sends when the item is already Backlog at the pinned version, one Status SET, a dropped reply with a fresh process, repeated recovery, and holds for drift, claim conflict, competitors, writer identity, expiry, native-stream change, wrong issue, ambiguous read, unchanged version, interruption after consume, and stale pre-send or post-publication views. Running it beside `test_projection_reader.py` on the candidate Core lane, while keeping prior coverage, fits a legacy pin that lacks this contract.

The raw read stays off the signed acceptance path. It uses a fixed item query with `updatedAt`, exact Owner revision, a complete public target, and separate viewer checks. Writer output is not proof. `status_repair.py` is one frozen operator grant and one non-retrying Status SET. Intended Backlog is derived from the published child fold and the pinned option. The claim key is target plus publication. The digest covers the whole repair grant and the exact SET payload. A consumed claim is observe-only. Publication is a deterministic expected-tip successor on an isolated copy, replayable only for that successor, with no GitHub atomicity claim. Later drift holds.

The proof pins #1437 tip `5304e95b51a161a103947ea1e9456f2754accb1c`, child `3e507f8bf7538b3b36c03f04513341c77f543fb7`, and event `5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8`. It uses disconnected file-only Git, a simulated reader, fresh synthetic authority, a durable unique claim committed before mutation, process death after one change, restart on the same ledger, one claim and one SET, and retained before, intended, observed, and final evidence. Original history stays unchanged.

Material correctness, scope, and evidence checks close with no open findings. This acceptance covers this plan digest only. Design acceptance, PR-head acceptance, and any code change remain separate gates.