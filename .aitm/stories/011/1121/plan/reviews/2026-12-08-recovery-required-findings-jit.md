PASS

Material findings: none.

The plan is a precise, testable repair on the existing recovery intake. A fresh pass must refuse an unresolved required finding without appending, allow an explicit resolution only with the exact prior-capsule reads pinned in the request, and hold on a missing or tampered retained capsule. Selection is limited to earlier `core.review.recorded` events with a capsule digest in the same fenced journal prefix, in journal order, with capsule-less rows skipped and optional findings left optional. The re-open case makes that order checkable.

Authority stays inside the installed recovery intake. CLI flags, issuer and holder independence, evidence type, operation kinds, serialized events, publication semantics, and local and shared gates stay as they are. C61 rerun and stopped reconstruction stay in place. The change is confined to `recovery.py` and `test_recovery_review.py`.

Historical replay accepts the modern read set or the older custody, effect, and absent-output set only when the retained capsules and required findings still qualify at the committed base, and only when the operation digest, the single verdict append, and the postimage match that request. A third digest, a changed append or postimage, an unresolved finding, or a later capsule cannot authenticate the intake.

Acceptance is bounded to that behavior under the frozen #1080 candidate `0e7337f08f1edaa22be97bd6fbf4748a76c96dbb` on base `2ee870d4251bc5e2cec9b874af2c21a6122eb53d`, with the failed aggregate retained and source review kept separate.
