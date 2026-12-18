# #1246 · Grok 4.7 source review of c11b380ca

Independent CLI review with grok-4.7-build. Session `01a28735-fe64-73f1-bd37-f2232b893a38`. Request SHA-256 `603aa8328c69fd4588012dc0c7719066951952c4043d9a8deaeb8c707979e14d`.

REQUEST_CHANGES

The scoped release writes successful reconciliation receipts to the freeze’s external pending store. In `Operator.claim` and `Operator.verify`, the journal is chosen only with `self.frozen`. `release` never clears `frozen`; it only sets `released` to the decision key, and `claim` clears `released` before it records anything. After a release, restore and adopt still take `ports.external` for both the decision receipt and the confirmed baseline.

Defer-under-freeze is the only path that should use external pending storage. Baseline and decision receipts for an authorized restore or adopt have to go to the story evidence journal (`ports.journal`, under `evidence/housekeeping/drift/`). As written, a released reconcile can change GitHub or planning and still leave no baseline in that directory, so the next comparison keeps seeing drift.

`test_scoped_release` does not catch this: its `external` mock accepts every `put`, and there is no `journal` at all.

Fix: before clearing `released`, if the choice is `restore` or `adopt` and this key was released, record `decision` and `baseline` on `ports.journal`. Use `ports.external` only for `defer` while frozen. Assert that split, and assert that a second restore or adopt on that release raises and does not write.
