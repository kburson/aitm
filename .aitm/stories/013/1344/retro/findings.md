# #1344 · A successful graduation replay cannot certify board completion

**Supported for the tested external path.** Both revisions returned an empty pending list even when nobody had called the projector. An immutable graduation record establishes identity. Neither its original pending action nor the empty resume response answers whether the board was updated.

## Reproduction

Use the c21 allocator fixture with the GitHub issuer from test_backlog. Graduate two draft sources through IdentityAuthority and stories._external with a counting fake issuer. Make story 1 an epic and story 2 its child. Assert reciprocal links. Retain the publication revision and project-backlog operation ID. Inject the GitHub Projector and Exchange with a single status edit, a private fake project and one item per run. Repeat for both subjects, replacing the Core worker and GitHub client twice. Each repeat reads resume_external before the optional explicit projector call.

| Case | Writes before restart | Total after two restarts | Explicit projection outcome |
| --- | ---: | ---: | --- |
| Never sent | 0 | 0 | No call |
| Success | 3 | 3 | Completed |
| Every mutation reply lost after effect | 3 | 3 | Completed by readback |
| Interrupted after final write | 3 | 3 | Completed on retry |
| Interrupted after first write | 1 | 3 | Remaining two writes only |
| Wrong operation ID | 0 | 0 | Failed |

The three writes set a pending owner revision, status and final owner revision. Both initial commands reported the expected project-backlog action. All 24 subsequent resume observations were empty. No planning tip advanced during projection or replay and no projection.json appeared. The local c21 control retained pending until a local receipt was written.

## Decision

GraduationService.finalize_external_identity returns a fresh completed result when it finds a retained graduation. That branch does not consult the board. The projector separately recognized the expected state when given the same plan. The fake recovered without a new receipt format. It does not show that an installed controller can reconstruct that plan after losing all in-memory inputs. Require a separate, authenticated board check before crediting completion. Decide what must survive restart before designing storage.

[Execution record](../../1346/retro/execution.md)
