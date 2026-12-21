# #1241 · D8 hosted synthetic signoff

Codex · 2026-12-21T22:29:19Z. Passed the authorized synthetic scope. The temporary map was removed. [Viewer B](https://kburson.github.io/aitm/viewer/) and coverage remain live. No real dependency graph or field authorization. Stop in review for owner decision.

[PR #1394](https://github.com/kburson/aitm/pull/1394) delivered the [reviewed renderer](../plan/correction-results.md) at 48c197205169625aa358dc84c2ddf216eb3cadb9. [PR #1395](https://github.com/kburson/aitm/pull/1395) delivered [reviewed manual staging](../plan/hosted-review.md) at 114feb35a940bbe43bff83c4e1e688a9d2fc97e6. Both verified merges matched accepted trees and parents. Both sets of six push workflows and automatic Pages runs passed.

| Check | Run / attempt | GitHub outcome | Deployment | Pages artifact |
|---|---|---|---|---|
| Base after #1394 | [50906959365](https://github.com/kburson/aitm/actions/runs/50906959365) / 1 | success | 8740098324 | 17483942912 |
| Base after #1395 | [50912960922](https://github.com/kburson/aitm/actions/runs/50912960922) / 1 | success | 8740816815 | 17484844081 |
| Hosted synthetic D8 | [50913648569](https://github.com/kburson/aitm/actions/runs/50913648569) / 1 | success | 8740854813 | 17486461324 |
| Held refresh rejected at deploy | [50913913311](https://github.com/kburson/aitm/actions/runs/50913913311) / 1 | failure | — | 17486072337 |
| Restore B only | [50914449430](https://github.com/kburson/aitm/actions/runs/50914449430) / 1 | success | 8740945358 | 17485273996 |
| Revoked request rejected at staging | [50914636022](https://github.com/kburson/aitm/actions/runs/50914636022) / 1 | failure | — | — |

The two failures were required negative controls. The first job reached the upload hold before the operator removed the temporary selection. The downstream job refused the obsolete generation before Pages activation. A regular refresh restored B without maps. Replay failed before upload. The temporary environment entry is absent and the original selection metadata is unchanged.

## Release and browser evidence

- Public HTTPS origin https://kburson.github.io with temporary path /aitm/viewer/maps/. The page and 11 file routes returned approved bytes. Thirteen alternate paths returned 404. The map validator returned 304 for unchanged content.
- Synthetic map SHA-256 c84c18ab3317200a919b14abcc4aeaa1b7523d1103cb724f0c880f77dd1fb71b. Full 11-file inventory SHA-256 8e92bac037b47a997e88ea8127f4f53e4cf54f39b10285810dfc93d3ae8139bd. Hosted archive sha256:b6c897488516d122206e0860b887893fc84acf7f9efcd50bf9f4e37af058ebf6. Restored archive sha256:829117acd111201246529f9449d21a450232fef7fc9059a570b557fccc73b369.
- Installed provider generated the scoped fixture URL and rejected zero and foreign namespace. Installed Core and Viewer reproduced identical files across hidden-only edits and native clock changes. The trusted source binding remains private. Exact content hashes and whole-archive comparisons covered graph, audit, metadata, counts, links, and absence of raw native exports. No offsite requests or sensitive diagnostics observed.
- Chrome verified the public identity and UTC cutoff 2026-12-21T20:00:00Z, three children, two arrows, an omitted-edge witness, four details, restricted coverage, withheld readiness, keyboard focus and 375px layout. All 11 responses matched on actual and controlled clocks. Fresh at 24 hours and stale one millisecond later on the open page.
- Private installed refresh races suppressed late responses after narrowing and denial. Live generation withdrawal and retry verified publication control. All 25 map paths returned 404 before, after and following replay. The restored Viewer and coverage matched their approved bytes. This does not recall caches, saved copies or historical Actions artifacts. Public static delivery cannot enforce per-user revocation.

Real publication would require a separately reviewed source, dataset, audience, field and release contract. The fixture-only renderer cannot publish a real graph. No further work authorized here.

## Agent Cost

Partial hosted slice only. Earlier checkpoints are separate. Implementation clock, billed cost and Codex turn usage remain unknown.

| Activity | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · Hosted plan 5 | 9728 | 11299 | 6270 | 0.02212788 | Unknown |
| Grok 4.7 · Hosted SAR/XPR | 2304 | 29101 | 20510 | 0.06202076 | Unknown |
| Hosted review subtotal | 12032 | 40400 | 26780 | 0.08414864 | Unknown |
