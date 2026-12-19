[00:40:56]
# Verdict: **REQUEST_CHANGES**

**Supplied SHA-256:** `735d1d0d23dd90470c66cf1241a5330328cee19f3b7f3dc615a2d298f0eb7931` (artifact.md)

## Prior blockers

All eight prior blockers are resolved:

| Blocker | How it is resolved |
|---|---|
| B1 | M14.1 and the preamble use the M03 registration ID, and M03.1 binds it. |
| B2 | M14.6 ranks by engagement count regardless of outcome. |
| B3 | M03.5 adds trust enrollment, covering confirm, refusal and checkout-supplied trust. |
| B4 | M03.1 adds the local-only, no-remote test. |
| B5 | M05.7 is added. |
| B6 | F5 has ordered signoffs and Actual coverage. |
| B7 | The per-epic checklist adds readback and the evidence package. |
| B8 | Q1 pins `f4c112179`. |

## Checks that pass

- **Dependencies:** epic dependencies match the spec exactly.
- **Story caps:** every new epic has at most eight stories, and every leaf is at most 4h.
- **Totals:** epic hour totals are correct (M05 is now 28h with 7 stories).
- **Ranks:** 283.3–284.5 fit before 285.
- **01/02:** both stay inside #1249 with the owner, hosted-window, production-grant and next-wave gates intact.
- **Slot count:** Q5 uses 15 slots × 2 subjects = 30, which matches the 1 + 14 slot structure.

## Material blockers

1. **M10.5 omits assurance.**
   - **Problem:** The spec credits prior reviews only with verified actor, independence, **assurance**, current scope, resolved findings and approval. It also says "Missing assurance blocks." M10.5 lists every criterion except assurance and has no blocking case for it.
   - **Fix:** Add assurance-level verification to M10.5, with a test that missing or insufficient assurance blocks credit.

2. **M08 does not cover "No credentials or direct browser filesystem access."**
   - **Problem:** M08.3 rejects cross-origin, cross-project and write requests. No story asserts that the viewer session exposes no credentials and no filesystem access beyond the Core snapshot.
   - **Fix:** Add this to M08.3 as a refusal test. Requests for arbitrary paths and credential material must be refused.

## Optional suggestions

- **M03 preamble:** Clarify that the "explicit version manifest fixture" is a hand-committed `.aitm/version.toml` usable in production. A test fixture alone would not make M03 independently useful.
- **M03.2:** Add a component compatibility check alongside hashes and platform.
- **M08:** Name "no credentials" in the demo's security assertions.
- **M14.5:** Name handoff explicitly, alongside named help and waiting reviewers.
- **M15.1:** Deduplicate by the M03 registration ID instead of the store UUID, for consistency with M14. Also state that there is no machine-global floating release.
- **M04:** State "No CLI knowledge required" as an acceptance criterion.
- **Q1/Q6:** Restate the pilot prohibitions: no repin, manufactured trip, identity clearing, approval reuse or withdrawn procedures. Also state that network grants are not inherited.
- **Q7/Q8:** Note that direct-to-default work qualifies on its own verified target.
- **F2:** Say "back up, including non-Git state" explicitly.
- **F4:** Restate "restore before publication" next to forward recovery.
- **Delivery contract:** State that no new epic inherits the manual closeout exemption.
- **Header:** I still cannot verify spec SHA `efe1ac67…` from the supplied text.