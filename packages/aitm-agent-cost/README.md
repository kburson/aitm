# Agent Cost Capture

This private Python extension adds optional session evidence to Core. Core alone works without either optional distribution. No service starts at import. Use an isolated Python 3.13 environment with the approved private Core wheel and its locked dependencies. Install the reviewed Usage and Agent Cost wheels together using `uv pip install --offline --no-index` with both local filenames. Select `agent-cost` in Core's `extensions.enabled` list. Restart the host after installation or policy changes.

## From capture to a story

1. Use the installed [aitm-effort session commands](../aitm-usage/README.md) to enroll only the intended session, record attempts and publish sanitized receipts under the existing operator policy. Keep native logs, private IDs, keys and the local ledger outside Git.
2. Freeze a pinned report and produce its v1 Core export. A trusted operator or host must authenticate the destination project, exact member set, report, coverage roster, timing authority, pricing and bundle before invoking this API. Never build the approval from the untrusted submission. A hash alone does not authenticate an operator.
3. Supply one `aitm_agent_cost.cost.Pin` per member through that protected channel. Use the artifact commit, report ID, story number, UTC strings in start/end/cutoff order, local rate card and its SHA-256, SHA-256 of canonical manifest inputs (including the trailing newline), and SHA-256 of the exact `render_core_bundle` bytes. Use the same private 32-byte scope key as the exporter.

```python
from aitm_agent_cost.cost import reconcile

report = reconcile(planning_repo, project_uuid, approved_members, pins, scope_key)
direct = next(row for row in report.direct if row.story == story)
result = direct.submit(project_uuid, core_source)
```

The trusted caller binds the project UUID to the backend. Supply a Core-owned `UsageSource` at the current story snapshot with the enabled registry, extension `agent-cost`, event `agent-cost.usage.recorded` and version 1. Each submission covers one graduated story. Core checks authority and freshness. On ambiguous delivery, reread the story and retry the identical pin with a fresh snapshot and operation ID. Stop on conflicting provenance. Preserve the original artifact commit for retries.

## Reading a report

Each direct row retains coverage and hold reasons. Tokens are recorded subtotals in cached input, new input and output order. A missing amount stays unknown. Only scoped compatible prices count toward the standard API estimate, in trillionths of a US dollar. Partial quantities are recorded subtotals. Keep the referenced report and export for audit. No billing, Actual or close decision is implied.

Use `report.inclusive` for the selected member set. Check `complete` before showing a total. A new rate or corrected report creates another immutable alternative. Never sum historical Core receipts. On an unavailable artifact or invalid selection, withhold the report and resolve the missing evidence before retrying. Do not substitute zero.

## Private qualification

From the repository root, run `bash packages/aitm-agent-cost/qualify.sh /absolute/core-checkout /absolute/empty-scratch` with uv 0.10.6, Python 3.13.9 and Core commit `ad86ece8ca4d7158a35603cf4da48c64007eaecb`. The script checks Core and dependency pins, prints each wheel digest, tests installation combinations and runs the installed producer and receiver suites. The scratch folder retains the wheels. Publication requires separate authorization.

The pinned Core supports v1 only. Qualification checks that importing the optional `metrics_prices` module on this installation raises an explicit unsupported-version error. A separate required run exercises every v2 pricing test with Core from the candidate checkout and the same installed Usage and Agent Cost wheels. The candidate commit and tree identify the tested Core source.
