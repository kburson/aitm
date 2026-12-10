# C50 regression and one-time release benchmark

The owner directed removal of the 400-sync workload from recurring regression and retained it as a one-time release qualification benchmark. This supersedes the earlier C50 JIT schedule for that workload. The earlier timeout and scale evidence remain in the story history.

## Recurring regression

Use the production sync handler in one real Git clone and the installed CLI executable in the other, with one bare planning ref. Set up two disjoint story writes. Commit clone B's installed sync after clone A has prepared its leased push, before A sends that push. Require Git to reject that stale lease, require the publisher to replay A once, and read back both operation records and exact bodies from clone B. Assert one publication per write and exactly two new commits. Retain the four conflict cases and four recovery cases.

The C50 source candidate and EP19 integration require current JIT and source acceptance, exact hosted CI and trusted verification with the bounded regression tests. The CLI witness map names the new bounded selector.

## One-time release qualification

#72 consumes the C50 scale result during exact Core release qualification. Run this workload once by explicitly selecting its file from the pinned release source and installed Core environment. Ordinary pytest collection and recurring hosted Core shards omit the benchmark.

```sh
benchmark_result_dir=$(mktemp -d)
uv run --locked --no-editable --package aitm-core pytest \
  packages/aitm-core/tests/performance/c50_release_benchmark.py -q \
  --basetemp "$benchmark_result_dir/pytest" \
  --junitxml "$benchmark_result_dir/c50-release-benchmark.xml"
find "$benchmark_result_dir" -name c50-release-result.json -print
```

Require 400 unique verified publications in a common real planning history and the final exact 50-line body for each of eight stories. Retain the release commit and tree, installed build identity, elapsed wall time, platform and Git version, pytest receipt, and the benchmark JSON with final shared ref, all operation IDs and body digests. Run outside the recurring CI time budget in an isolated environment with enough time for the full workload. #60 hands off the runner, bounded regression proof and release requirement. #72 owns executing and retaining the full benchmark result.
