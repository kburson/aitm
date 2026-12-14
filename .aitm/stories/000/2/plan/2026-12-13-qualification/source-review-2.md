[21:52:45]
**#228: PASS.**
- The alias test now feeds the real draft path through `source.alias`. `first` resolves to #2 and dedupes against `same`, so two observations are admitted and the scope switch follows.
- The conflicting-alias control returns `identity-conflict` and rejects both observations.
- Unlinked overlap is covered by the cited dashboard tests, whose output is attached: `test_cross_story_overlap_holds_only_the_shared_time`, `test_stable_observation_and_seed_overlap` and `test_unsupported_supersession_holds_only_bound_target`.
- Unknown aliases fail (`one()` raises `ValueError`).
- The earlier checks still hold: split arithmetic, 10,605,711 ms Partial, hold on partial publication, interruption recovery and fresh-clone equality.

**#229: PASS.**
- `native.json` now has per-story `non_turn_counts` (2 missing markers each, plus idle counts). Turns sum to 793.
- The parts sum to 733,118 ms direct, and 2,063,915 + 733,118 gives 2,797,033 ms.
- `fixed()` now verifies each clone via `READER`, so `second` is also checked as clean bc8063b.
- Both clones hash to fa82de37….
- `timing.py` is in the reproduce steps, with output in `c01.txt`.
- The caveats are disclosed: digest format-check only, unit-contract eligibility, and other hosts excluded by scope rather than a negative test.

**#2: PASS, ready to close children then tracker.**
- The recheck covers 22 epics, 10 prerequisites and 23 PRs.
- The owner-decision links are present in each issue.

**Required at closure (not defects):**
- Put the disclosed caveats in each closure comment. The alias and split proofs are two hard-coded sets that show the mapping, not a general mechanism.
- Close #228 and #229, then #2.
- Run the board readback afterward and record it. It is still outstanding.
- I couldn't check the owner-decision links on GitHub, so confirm them during the readback.

No material unresolved defects.

## Coordinator disposition

Claude Sonnet 5.5 independently regraded the [revised source and evidence](https://github.com/kburson/aitm/tree/3d638326b464bdd1762eabe44d80e85c416009dd/.aitm/stories/000/2/plan/2026-12-13-qualification). The coordinator verified the decision links via authenticated issue body readback. Scope and limitations are retained in each issue sign-off. Acceptance applies to historical Codex evidence plus disposable controls only.

Both children passed Test. During the Project move to In review the coordinator selected Discarded in error, immediately corrected both items and verified In review. Both issues remained open throughout and neither received a Discarded disposition.
