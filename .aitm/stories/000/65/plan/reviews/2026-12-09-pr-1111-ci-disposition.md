# PR #1111 hosted lint disposition

The immutable pull-request run for candidate `2f9999d85290408414656b341747d6286cdc91f5` reported Markdown rules MD022 and MD048 in `docs/learn/core-cli-walk.md`. The hosted file checks recorded the absent heading separator and five tilde fences. [Hosted run](https://github.com/kburson/aitm/actions/runs/48372114557)

Candidate `8e584b5aaad89f769b7866a52f229a4139109cfc` adds the heading separator and uses the repository's backtick fences. Its package and test paths are byte-identical to the earlier candidate. The pinned local file checker reported zero issues, and the successor hosted `file-checks` job passed. [Successor hosted run](https://github.com/kburson/aitm/actions/runs/48373242212)
