# Initial review of 08299f626

Grok 4.7 session 01a28790-3530-7a33-8b13-ec433c650272. Request SHA-256 f64d41340a7323fbf4aa3d8d089359f10e1185f8e16deea4464be5e166b59fcb.

REQUEST_CHANGES

The packaged publication checks in `_integrate_and_close` run for every walk and dereference `walk.bare` even when it is absent.

- `run_core_walk` still builds non-packaged walks with `shared=False`, and it asserts `walk.bare is None` unless `fixture_policy.name == "packaged"`.
- The new checks that replaced `assert len(manifest["results"]) == 14` are unconditional: `signed["publication"] == "verified"` and `git(walk.bare, "rev-parse", PLANNING) == terminal.revision`.
- The close path now always passes `publication=walk.publication`, so a local walk no longer uses `publication="not-applicable"`.
- `--refresh` is tied to `self.bare` inside `LocalWalk.explain`, but these seal asserts are not under that same condition.

Gate the verified-publication and planning-ref asserts, and the `walk.publication` argument, on the packaged shared walk. Leave the non-bare walk on its existing publication mode so `git` is not called with `bare=None`.
