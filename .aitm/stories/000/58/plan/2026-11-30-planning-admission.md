# C64 Planning admission

Project 24 moved rank-40 #58 to Planning. Request `2026-11-30T14:07:07Z`, response `2026-11-30T14:07:08Z`, verified native readback `2026-11-30T14:07:09Z`. #483 is Dev and #50, #63 and #64 remain Closed as Completed and Done.

| Native prerequisite or required sibling | Delivered PR | Verified ancestor |
| --- | --- | --- |
| #17 | #557 | `30552dd22c88167887da6b89f0d4b453aba77a37` |
| #18 | #558 | `0be7dd77f6c60e302f2c4dce1279d08f749c5a2b` |
| #27 | #572 | `e987753747fa05eb29884fb58d6180911c805dfc` |
| #50 | #617 | `3a51d84b9b0ee2ae50db83bf735458d0f4b88165` |
| #63 | #618 | `9f1a5395d1aa726d50b5bb6f96861f46054e67cf` |
| #64 | #622 | `c81f990c421d5df690c40304f9792f22134ea133` |

The accepted fixture contract is bounded to `tests/support/shared_store.py` and `tests/integration/test_shared_fixture.py`. It produces disposable real Git clones, explicit barriers, reproducible seed-driven ordering, authoritative command and operation capture, and failure evidence through cleanup. The test will exercise one external Git contract with the fixture and verify the publication, allocation, action and repair injection seams from the delivered producers. No production code, external service or general scheduler is required.

The exact integration target is `c81f990c421d5df690c40304f9792f22134ea133`, tree `ad49c3ef34a611eb5161112af126f37aac820a93`. #58 owns #616 aggregate admission. The leaf and aggregate require both hosted qualifications, trusted and independent review, and verified landings. Aggregate proof must include retained sync/retry, installed extension enablement and accepted required-scope reconciliation. #58 and #483 remain open through exact trunk push CI and publication.

Verified separate Dev admission is required before implementation. This checkpoint records no runtime transition or implementation clock.
