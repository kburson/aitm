# AITM TIA

Build with `uv build --wheel --no-sources packages/aitm-tia` from the repo root.
Install the wheel with private Core 0.1.0. The TIA wheel has its own version
and release decision. The hosted verifier remains authoritative.

## Advisory selection

Run `aitm-tia evidence.json --sha256 "$TRUSTED_PIN"`. Supply the SHA256 of
the exact UTF-8 bytes through an independent trusted channel. Review the
JSON mode before using obligations. On `full`, an error, or missing input,
run the baseline. An empty list on invalid evidence means no IDs are trusted.

```json
{
  "schema": "aitm-tia/v1",
  "base": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "tree": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "changes": ["src/cost.ts"],
  "inventory": ["smoke", "cost spec", "other"],
  "mandatory": ["smoke"],
  "readers": {"src/cost.ts": ["lib/api.ts"]},
  "owners": {"lib/api.ts": ["cost spec"]},
  "uncertainty": []
}
```

This selects smoke and cost spec. The producer supplies both Git tree IDs,
all changed paths, complete candidate inventory with globally unique runner
IDs, mandatory controls and the union of dependency and ownership facts
from both sides. Map each input to its direct readers and each owned path
to its test IDs. Include any unresolved impact, dynamic dependencies,
inventory changes or unsupported inputs in uncertainty. TIA computes
transitive impact from these facts. A digest binds the input bytes but
cannot establish completeness of the producer's analysis.

## Core

Enable extension and test strategy `tia` in committed Core policy.
Set `AITM_TIA_EVIDENCE` to an absolute file path and `AITM_TIA_SHA256`
to its independent pin. Include the exact C95 SelectionRequest digest in
the additional JSON field `request` and use its base and source trees.
The producer must account for the complete capture including extra files.
Only captured Python paths or node IDs can narrow a managed command.
Missing evidence follows Core's on-unavailable policy. Uncertain evidence
requests baseline. No producer is installed automatically.

## Verification

The private TIA workflow rebuilds pinned Core, installs both wheels and
runs the unit suite, installed discovery and CLI check, and nine pinned
issue #423 replays. The replays translate the predeclared ownership and risk
facts, then compare mode and exact IDs to recorded probe outputs.
