# C19 focused Git contracts

[PR #620](https://github.com/kburson/aitm/pull/620) keeps five independently observable Git contracts with short, isolated histories. It covers installed happy-path intake and atomic discard, second-clone replay, a competing local ref update, disjoint and overlapping competing remote updates, and a same-name tombstone collision. The recovery seeded only the preexisting drafts for the targeted ref boundaries. It preserved real ref operations and restored the three contracts called out by the initial independent review.

| Identity | Value |
| --- | --- |
| Base and first parent | `50b7c3c8a1ff8004e6bdae40a78c240d55d8295b` |
| Head and second parent | `6f636a286dae176c1f13ea0a9a0fea3d22cc544c` |
| Synthetic merge | `51fb3c361493d0d323b184d94628c3b5ffa56319` |
| Reviewed and delivered tree | `17c01b3bf38ba952c982859e28c2a21f1d90cbc9` |
| Verified trunk landing | `71ccd18fb83fffaadaf3877d4d3937032df23887` |

| C19 Git contract | Hosted Linux case seconds |
| --- | ---: |
| Competing attachment remains on the remote | 0.891 |
| Disjoint advance and original tombstone tree | 1.092 |
| Installed intake, atomic discard and second-clone replay | 3.719 |
| Competing tombstone collision and retained recovery | 2.727 |
| Lost local ref CAS and published retry | 1.096 |

The locked macOS test file dropped from 15,152 to 7,882 top-level Git processes and from 149.84 to 76.86 seconds under the same Git Trace2 measurement method. Two recovered cases still exceeded 10 seconds in the instrumented macOS run. All five were below four seconds in the exact hosted Linux run. [Baseline slow-test inventory](2026-11-30-integration-timing-audit.md)

The earlier serial Core run [46419199420](https://github.com/kburson/aitm/actions/runs/46419199420) was cancelled at the eight-minute limit. The first draft on sharded CI qualified but failed independent review. The recovery qualified [Repository CI 46423126627](https://github.com/kburson/aitm/actions/runs/46423126627/attempts/1) and [Core CI 46423126659](https://github.com/kburson/aitm/actions/runs/46423126659/attempts/1) with 1,276 Core unit and 110 integration out of 1,386, and 1,644 Usage unit and 142 integration out of 1,786. Both floors and strict ratios passed. The trusted pre-readiness verifier passed at `2026-11-30T12:58:29.029999Z`. Readiness was observed at `12:58:46Z`, and the complete 117,581-byte Grok 4.7 source review returned PASS with zero tool calls. Packet SHA-256 `5c9722853f1d85d399921536f9bcbd847435a5a3f3508b623ad175edb50a1dcd`. Invocation and return observed `12:58:47Z` and `13:00:24Z`. The reviewed tree verifier and every branch gate passed before GitHub recorded the merge at `13:01:24Z`. Exact ordered parents and tree were independently verified at `13:01:27Z`.

[Exact trunk push CI 46424226321](https://github.com/kburson/aitm/actions/runs/46424226321/attempts/1) passed on the recorded landing. The coordinator verified the conclusion at `2026-11-30T13:05:56Z`.

| Agent and observed turn | Cached input tokens | New input tokens | Output tokens | Verified billed cost |
| --- | ---: | ---: | ---: | ---: |
| Codex delivery | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 first source review | 3,200 | 35,628 | 6,125 | Unknown |
| Grok 4.7 recovery source review | 3,200 | 36,837 | 6,262 | Unknown |

This prerequisite changes no native EP14 lifecycle state and creates no implementation clock.
