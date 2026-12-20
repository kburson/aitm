# #1363 · GET-only access to existing #1239 for #1357

**Feasible with a trusted local CLI account. Credential-level read-only access remains unproved.** A disposable external reader obtained the required observations without invoking Core initialization, activation, native binding, the disposable GitHub host or housekeeping runtime. No product integration or delivery authority follows. The #1356 review hold remains.

## How it worked

Use the interpreter from the private f4c112179b6a5473460eebf70ea1cb101ddcd45f build with isolated mode and bytecode writes disabled, outside the repositories. Planning base 5b61be8802ff71ffb501f42c7d595352c35edacc. Launch the absolute GitHub CLI 2.97.0 binary with a fixed argument list, explicit github.com hostname, GET, included response headers, no-cache requested and no shell. The child inherited the selected user's HOME, a minimal PATH and noninteractive CLI flags. No token in reader arguments, logs or state. No prompt, token extraction, new credential or grant.

The one-shot reader accepts only named operations mapped to fixed paths. No caller-controlled URL, body or verb. Require the expected account before reading and the same actor ID afterwards. Enforce a 60-second monotonic deadline, bounded per-call timeouts and single use. Stop on status errors, partial lists, unexpected paging or an incomplete observation. Reject missing Git objects and require both remote heads to match local refs. This spike holds on pagination rather than fetching further pages.

| REST reads per successful observation | Count |
| --- | ---: |
| Authenticated user before and after, repository | 3 |
| User-owned Project 24, field definitions, filtered items with five field IDs | 3 |
| Issues #1, #1239 and #1240, plus #1 sub-issues | 4 |
| #1239 blocking and blocked-by, #1240 blocked-by | 3 |
| Git refs for trunk and planning | 2 |

For the user-owned project, GET the fields collection and then the items collection filtered to the repository and issue. Include the five reviewed numeric IDs in the fields parameter. The default item returned only Title. Supplying names in place of IDs returned HTTP 400. Require one unarchived match, immutable project and item identity, matching issue and repository, and an exact field set with the expected types. No GraphQL POST was necessary in the reader. Creating and tracking this research issue used separate, authorized GitHub operations.

## Results

- Two independent launches produced byte-identical sanitized summaries and request lists. The final control run checked all 15 invocation argument lists and matched that summary. The login-free HOME control stopped at the first request with no result.
- Both sides of #1 parentage and #1239 blocking #1240 matched. No incoming blocker on #1239. Project 24 showed Backlog, P3, M, rank 330 and 3.75 estimated hours. Issue acceptance text matched planning. The known rank 140.6 in issue prose remains a warning. Comparison isolated that one difference for research only. No acknowledgement was granted. The six planning files were hashed without interpreting or changing the old draft event.
- 48 negative controls held. Thirteen invalid requests including POST, PATCH, PUT and DELETE failed before the transport double ran. Fifteen further cases covered elapsed sessions, late responses, HTTP errors including 401, pagination, malformed data, timeout, reuse and account changes. Twenty copied-response cases covered identity, incomplete project data, scope, relationships and stale heads. Several invalid payloads raised parsing exceptions. A product adapter needs safe error mapping. No live mutation attempt or real credential revocation.
- An initial harness comparison used integer dictionary keys versus JSON string keys. Serializing both summaries consistently fixed the comparison. The full suite then passed.
- Before and after the probe, local refs, checkout status, absence of Core store directories and CLI configuration file sizes and modification times matched. Readback of GitHub issue and board fields for #1, #1239 and #1240 was stable. This is neither a packet capture nor a comprehensive credential-store audit.

## Implications for #1357

The existing account reported push permission. Expiring the reader does not expire that login. A process with access to the same HOME could invoke other commands. The evidence supports restricting the reader's operations under the trusted local model. It cannot establish a separately scoped read-only token, a hostile-process boundary, or redirect behavior inside the CLI.

Propose explicitly selecting a reviewed CLI binary and account for the narrow read port, separating credentials from the test runner, validating all pages or holding and gating #1358–#1362 on a fresh installed proof. Return sanitized unavailable or conflict results without cached fallback. If credential-level enforcement is required, hold until a separately provisioned read-only identity has demonstrated this same project access. Do not widen the existing disposable host. Build provenance, full session integration and the separate #1356 acceptance wording remain outside this spike.

## Independent review and Agent Cost

Standalone Grok 4.7 returned PASS on the limited application-level inference from an experiment summary. No product or plan approval. Private spike-1363 manifest SHA-256 7840fd56c7e95693abe17dc7a8901c982bfe6e8374e24c21b468618da393fee3. One grok-4.7-build receipt 5c284f5532d3783878932955c284b17d1b1887eebb7b18b9260e2bb1697c7b40. Partial session coverage within two research hours. Actual unknown. Linked PR inapplicable for planning-only research.

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 | 9,728 | 10,486 | 1,009 | 0.0108426 | Unknown |
