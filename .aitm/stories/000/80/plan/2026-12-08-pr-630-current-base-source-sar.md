# Independent source review for PR #630

PASS
PR #630
base: abb229a07b983a026a9dfe091fe117cea041167c
head: 424c077073f998a73e98cbefe86e130139a6108a
merge: 8db4607b39c89bea978d52aca92d86837db2c0e6
tree: f3b1024c7d3dc035f8b93cc52b19d27b04f0ee9c
ordered_parents: abb229a07b983a026a9dfe091fe117cea041167c, 424c077073f998a73e98cbefe86e130139a6108a

The updated tree is acceptable for C79 source acceptance. `latest_managed_pre_push` selects the most recently opened current-generation `core.verify.local-pre-push` row before it reads phase or outcome. Dict order stays opening order because a later phase updates the existing execution key in place. Dev (`_current_managed_capture`), Review capture, closeout (`inspect_close_evidence`), and sign-off all bind to that row. A pending, started, uncertain, failed, wrong-candidate, or inapplicable latest run yields `candidate-capture-unavailable`, `ReviewUnavailable`, or `managed-verification-rerun-required`, and an older passing row is not substituted.

The durable witness is `CandidateAdmissionEvidence` on the Review-entry guard and on `ReviewActivated`. It carries the managed execution id, proof, and candidate, plus the authenticated pull request, repository, target, base, and `hosted_tested` subject. Activation recomputes that subject from the current hosted basis and refuses a moved tested tree or a different admitted execution. Closeout requires the activation copy to equal the entry witness and the latest run to equal the admitted execution, proof, and candidate. A null witness remains valid only for pre-C79 history. Unchanged-source recovery still applies when a fresh current-generation entry admits the new run and the retained capsule matches after binding and generation are reconciled.

The positive C42 path keeps an authenticated delivery whose result tree differs from `hosted_tested`, and cold replay repeats that closeout. Seeded C38 and C42 coverage uses production promote, Review activation, evidence reconcile, and sign-off for the interleave, pending, failed, hosted-subject, and admitted-execution cases, with no publication on refusal. The trusted verifier and local suite are for this same head, merge `8db4607b39c89bea978d52aca92d86837db2c0e6`, and tree `f3b1024c7d3dc035f8b93cc52b19d27b04f0ee9c`: verifier status pass, CI checks success, 3069 passed and 1 skipped.

REVIEW COMPLETE
