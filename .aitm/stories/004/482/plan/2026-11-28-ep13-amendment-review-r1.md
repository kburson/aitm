# Independent EP13 amendment review

Grok 4.7 reviewed the complete amendment packet with zero tool calls. Packet SHA-256 is `b1ebd0e28f6adf09748c8efa7e700c060c0a1a4f5f2a394e9cd203652b611b78`.

CHANGES REQUIRED. The proposed amendment `2056c9d8c19084226f80e2de198ba3cf41903f8ec945970d7813de47924d0f83` is reviewed against integration base `298467edb41cba639faa6f9283c5351fd0b4c4a9`. The digest is the identity supplied with the candidate. It was not recomputed.

Blocking flaws:

1. Same-attempt implementation recovery has no legal attempt fact. The amendment advances the authoritative attempt generation on an open implementation recovery and limits the producer to `store/workspace.py` and `cli/bind.py`, reusing existing CAS and fences. The installed `_bind_recovery` path accepts `RecoveryBinding` only for a closed, `terminal-closed` attempt under evidence-only recovery authority, and it reopens that attempt. The binding probe showed `persist` leaves the planning ref and story event stream byte-identical and records no retired session. Execution admission requires the attempt generation and binding to match the request. The amendment never names the session start/end (or other open-attempt) event the existing reducers will accept, nor the producer allowed to append it. Evidence-only `RecoveryBinding` cannot be that fact.

2. Already-lost holders stay invisible. Fail-closed behavior is specified for an unknown retained holder and for a fresh attempt that must not backfill by assertion. Generations already overwritten have no retired identity left to mark unknown. A current-holder projection then still compares equal to an envelope that lists only the survivor, so the lost implementer can pass `distinct-session`. Rank 15 has to treat pre-amendment recovery generations whose event stream lacks the retired holder as incomplete and ineligible for source review.

3. History scope drops attempt-level implementers. Inherited independence is every implementing session for the reviewed attempt and source. The amendment makes review read a complete history for the pinned generation. A generation-2 record that lists only the live holder repeats the probe failure. The retained sequence for a generation has to include every implementer of that attempt and source through that generation, including replaced holders.

4. Delivery proof ownership cycles. #46’s versioned verified-delivery proof is described as consumed by #49 and emitted by #48 after recovery, while #48’s admission requires #49’s verified delivery first and #49 is forbidden to depend on #48. #46 already owns ordinary Git observation at rank 30. The proof #49 consumes has to be the proof #46 emits. #48 may later recover through that same proof format.

The rank arithmetic, the added edges rank 15 → #21 and #42 and #45 → rank 15, the 21.5 → 25.5 hour rollup, the unchanged original child estimates, the held #45 clock, and the Core integration bound are consistent. With zero new Core units, `100 × integration < 8 × total` and the 92% unit floor both allow at most four new Core integration nodes. Five, six, and seven nodes require at least 5, 17, and 28 substantive Core units. Usage stays 1,644 + 142 with no new tests. Those gates are not the blocking defects.

SCOPE REVIEW COMPLETE
