# PR #1088 supplemental negative checks

Source was the clean reviewed commit `528a8c6f75718804e09e198b1746af2461a4d5c7`, tree `03d704341fa90de7a99b63a960423c076c01a35c`. The temporary checks used the committed fixture data and exact source from this checkout.

| Counterexample | Observed result |
| --- | --- |
| Later changes verdict | The actual Spike reconciler selected the later retained `changes` over the named earlier pass. It proposed exactly one invalidation and one `review-stopped → active` clock boundary, preserving used time. The authorization callback reobserved the same supersession. |
| Deleted deliverable | The test removed the regular artifact in the disposable bound workspace. The real qualifier reported positive deletion, and the Spike reconciler proposed and rechecked the atomic invalidation and clock resumption. |
| Failed validation | A latest same-attempt and same-generation failed summary superseded a prior pass. The real qualifier reported that failure's exact event ID as positive drift. The Spike reconciler proposed and rechecked the atomic invalidation and clock resumption. |
| Outstanding required finding | A previous-generation Spike capsule contributed an open required finding for the same attempt. The real Spike verdict intake refused the new pass before the write boundary. The committed C38/C73 tests also exercised retained finding rejection. |
| C31 trip | The Spike pipeline constructed an activation and clock-stop pair with the shared `NORMAL` operation category and unchanged C31 preflight port. An injected mutation refusal propagated to the caller. The committed C38 test separately exercised actual C31 overrun preflight and confirmed a `time-limit` trip, terminal-closed clock, and zero effective reviews. |
| Coincident Review exit | An injected CAS conflict coincided with a fresh planning view that had departed Review. The exact Spike reconciler reloaded and returned without retrying the activation write. |

`8 passed in 1.34s` using the temporary module plus the two committed shared-path cases below. The supplemental cases isolate the planning write, CAS contention, and selected authority ports while exercising the qualify/reconcile call sites. The already-verified native PR tests provide the installed command-path evidence.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=packages/aitm-core uv run --locked --package aitm-core pytest -p no:cacheprovider -q /tmp/aitm-487-delivery/test_1088_supplemental_negatives.py packages/aitm-core/tests/unit/test_c38.py::test_required_changes_resume_clock_and_time_limit_beats_new_pass packages/aitm-core/tests/unit/test_c73.py::test_a_pass_cannot_leave_a_required_finding_open
```

The checkout remained clean. This supplemental check changed no source, planning, or remote state.
