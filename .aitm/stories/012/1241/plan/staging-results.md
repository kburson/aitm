# #1241 · Staging and recovery verification

[PR #1396](https://github.com/kburson/aitm/pull/1396) merged at c82e1e4528829e28828606a501941b0f8814ae54 after renewed authorization and verification. [PR #1398](https://github.com/kburson/aitm/pull/1398) merged at 5a2b0f7897272eae3c89d2b16337d6c9d44b798f. Each integrated tree and both parents matched. Seven post-merge workflows succeeded on each revision.

## Source gates

Head 29b356031cacf1a43c5a46a1b475a5045398cc36, base c82e1e4528829e28828606a501941b0f8814ae54, tree 39f8f81cc6ffed52971ac94ffcf8d1d1cd042ebf, tested 804b74fbafd26be6b0f299d4993919472cc88edc. [Authenticated evidence](https://github.com/kburson/aitm/actions/runs/50959399071/attempts/1) and trusted verifier passed. Integration share 591/10566 (5.59%). All 162 protected files exceeded 90% on applicable metrics. Initial usage race passed three local repeats and final CI. First filesystem coverage failure prompted recursive fake tests and explicit site root validation. Local dashboard 196 passed plus 160 subtests, installed Viewer 50 passed excluding metrics read. Installed operator verified 15 staging cases, eight assets, seven order swaps, three repinned malformed packets and an isolated site-pin failure. The legacy synthetic control regenerated identical output. Narrowing, revocation and failed-refresh controls passed.

Scoped Grok 4.7 CLI fallback with tools disabled after unavailable primary registration. JIT 9 requested clearer authority and protocol. JIT 10 accepted. Initial code review requested installed framing and exact CI proof. Follow-up SAR accepted and XPR requested tested tree proof. Fresh authenticated GitHub commit and independent Git fetch confirmed the tested tree and parents. Final SAR and XPR accepted. Private receipts retained.

## Hosted synthetic regression

| Gate | Run | Result |
|---|---|---|
| Automatic after #1396 | [50958404761](https://github.com/kburson/aitm/actions/runs/50958404761) | Viewer B and coverage |
| Automatic after #1398 | [50964406497](https://github.com/kburson/aitm/actions/runs/50964406497) | Viewer B and coverage |
| Synthetic | [50965001788](https://github.com/kburson/aitm/actions/runs/50965001788) | Exact 487 coverage files, five Viewer files and 11 graph files |
| Revoke during post-upload hold | [50965192970](https://github.com/kburson/aitm/actions/runs/50965192970) | Expected rejection in deploy job |
| Restore | [50965618949](https://github.com/kburson/aitm/actions/runs/50965618949) | B and coverage only |
| Revoked replay | [50965814388](https://github.com/kburson/aitm/actions/runs/50965814388) | Expected rejection before upload |

Anonymous HTTPS and Chrome confirmed graph, audit, links without navigation, details, narrow keyboard controls, response hashes and age boundary. Verified temporary selection absent and both drill artifacts removed. Restore and replay checks confirmed direct graph paths absent. Previously downloaded copies and caches cannot be recalled. No real graph transfer. Remain In review under #1171 Dev pending owner decision.

## Agent Cost

Partial coverage for this slice. Prior slices separate. Actual engagement, Codex usage and billing unknown.

| Activity | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex implementation and qualification | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · JIT 9 | 9728 | 11008 | 3604 | 0.01649136 | Unknown |
| Grok 4.7 · JIT 10 | 9728 | 11405 | 5575 | 0.02078216 | Unknown |
| Grok 4.7 · SAR and XPR initial | 6016 | 28908 | 19826 | 0.0611252 | Unknown |
| Grok 4.7 · SAR and XPR framing | 9728 | 28040 | 13700 | 0.04866896 | Unknown |
| Grok 4.7 · SAR and XPR tree | 9728 | 29055 | 11418 | 0.04470388 | Unknown |
| Known review subtotal | 44928 | 108416 | 54123 | 0.19177156 | Unknown |
