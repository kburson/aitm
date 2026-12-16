[16:15:54]
VERDICT: PASS

I reviewed the supplied text only and ran nothing. The pass rests on reading the diff plus the supplied CI and coordinator reports.

**Scope reviewed:** #1209 only: the optional v2 sidecar reader, timeline UI, demo fixture, smoke test and CI lane. I did not review Core's reducer, manifest builder or board projection, which belong to other children.

**Why it passes**

- **Trust boundary** (`metrics_read.py:project`). The reader fails closed on every pin the plan names:
  - Snapshot commit and tree, scope (project, root, story, tree), report digest, manifest digest, SHA-256 of the manifest bytes, and cutoff must all match.
  - `decode()` enforces the canonical envelope.
  - The manifest must be canonical RFC 8785 bytes, so duplicate keys cannot survive.
  - `_unique_fields` rejects duplicate keys in the authority file.
  - Open cycles are rejected, which matches spec E ("consumers reject … pending results").
  - Usage cutoff is bound separately from the report cutoff, so late pricing does not move timing.
  - `attach` builds the projection before mutating `data`, so a failure leaves the snapshot unchanged.
- **Privacy.** Actors and non-approved grants are aliased per report. Unknown interval keys are dropped, unknown reasons become `other_gap`, and owner, references and cycle IDs are not exported. The canary test covers a subject, an interval key, a reason, an owner and a reference.
- **Boundary handling.**
  - Reversed spans and spans past the cutoff are rejected.
  - Approval intervals must end at a cycle acknowledgment.
  - `utc()` handles values above Date's 8.64e15 limit.
  - A verified zero renders as `0`, not "Unknown", because `??` is used and not `||`.
  - Ratios render only when a complete, same-cutoff, same-view and same-subject Actual > 0 and an effort measure exist. The tests cover the zero, missing, partial and mismatched-actor cases.
- **Semantics checked against Python 3.13 and Pydantic 2.** No alleged bug was supplied, so I checked the plausible ones. None is a defect:
  - `class Manifest(Record, extra="ignore")` is valid class-kwarg config override.
  - `type` aliases work in Pydantic models.
  - Strict JSON-mode validation accepts arrays for tuples and strings for enums.
  - `StrEnum == "approval"` is true.
  - `Path.with_suffix(".manifest.json")` is legal.
  - `demo_timeline`'s `view=fields.pop(...), **fields` evaluates left to right, so there is no duplicate-keyword error.
  - `ValidationError` subclasses `ValueError`, so the `pytest.raises(ValueError)` checks are valid.
- **Evidence.** The CI evidence names the exact tested merge, which includes head `942ad693…`. The current-Core lane (`viewer.yml`) runs the v2 tests separately from the pinned v1 wheel lane, which preserves the old reader path. The web tests cover sequential, staged and parallel shapes (6/3/1 h), the CI-trailing case (2 h Actual, 1 agent-hour, 0.5), the late-price revision and legacy v1 labelling.

**Non-blocking items to disposition (no confirmed failure)**

1. **Shared work has no interval lane.** `LANES` and `ACTORS` do not include a shared lane, so a shared contribution with evidenced start and end is silently dropped from the axis. It appears only as a `view=shared` measure. Story AC1 says "shared work on one time axis", while the plan lists it only among "contributions". Record that reading explicitly in the README, or add a `shared:` lane.
2. **Manifest schema is defined in the viewer.** `Manifest` and `Disposition` are viewer-local models. `Disposition.basis` is a `Basis` enum and `recovery` is limited to two literals, so a valid #1207 disposition outside those values would reject the whole sidecar. The tests build manifests by hand, and the diff shows no fixture produced by Core's manifest code. Please confirm the contract against #1207's real output before #1210 relies on it.
3. **Weak test for the v1 wiring.** `test_local_export.py` asserts `snapshot(..., Path("absent.pin"))["status"] == "unavailable"`. Under the pinned v1 wheel that passes because the lazy import of `aitm_core.metrics` fails, not because the file is absent. Nothing exercises `snapshot()` with a valid pin, the `--metrics-pin` option, or the `--demo` conflict check. I could not see how `read()` caches its result. If it returns a shared object, `attach` would leak `timeline` into later calls, so verify that.
4. **Hours precision differs from the board.** The viewer uses JS `toFixed(3)`, shows `<0.001` for small values and states no precision. Board projection is half-even to 4 dp. Example: 540 agent-ms shows `<0.001 agent-hours` here and 0.0002 on the board. The exact ms is available in the row details, so this is not wrong, but state the precision or reuse the 4 dp half-even rule so #1210's "stated precision" comparison is unambiguous.
5. **Concurrency string is shown raw.** Core's validator quantizes ratios to 18 dp, so a real export may display `0.500000000000000000`, while the fixtures use `0.5`. Trim trailing zeros for display.
6. **Estimate basis is operator-supplied.** It comes from the pin, not from the story or report, and is unverified against the story estimate. This is acceptable for now but should be documented as trust-on-operator.
7. **Weak assertions.** The "overlapping diagnostics don't change Actual" test only checks for text (the viewer never recomputes Actual). The 2 h / 1 h-wall case matches `/2 h/` loosely, so it would also pass on a wrong engaged-wall value.

**Not established by this review:** whether live Core exports render correctly, parity with the board, and anything the hosted CI run actually executed beyond the supplied check list.
