# PR #1466 · Codex self-review

Base 472dea82899fd2ee66372bb458ecd3c8c243555a, head 7788f9402a4cf5c6b8e71b6e8ef1efab581f02b8, tree e06cfb0d7ace0e9d117e55441d51fabd1c132c5e. Pass for independent review. [Complete patch](candidate-2.diff) uses zero surrounding context for the inventory to omit a long unchanged line.

Checked installation binding against configured repository and policy, local Git URL resolution for both directions, current schedule pin checks, bounded HTTPS and subprocess calls, observation and permit separation, and journal reservation before dispatch. No fixture credentials or consumer destination added. Signed fact supply and actual bot access still need live qualification. See [disconnected results](../../../plan/connection-results.md).

Provider code and tests match 079843fe9. The offline rebuild matched the recorded wheel digest. Ruff, diff whitespace and external-call guard passed. CI now routes all three new test files to candidate Core, avoiding duplicate runs against the older pinned API. The 14 inventory additions pin exact syntax, symbol, kind and file. No guard changes. [Installed suite](units-2.log).
