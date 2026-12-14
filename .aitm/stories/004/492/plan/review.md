# Independent Grok design and JIT review, 2026-12-14

**#515 PASS**

**#516 PASS**

**#517 PASS**

**#518 FAIL**
- The accepted proof is to install the exact wheel and land `aitm-tia` under its own release authority. This design only merges `codex/492-tia` to shared trunk and leaves publication as “private artifacts pending release direction,” with no independent release step.

## After amendment

**#515 PASS**

**#516 PASS**

**#517 PASS**

**#518 PASS**

The binding amendment closes the prior blocker. After verified landing, the exact qualified wheel is published to `~/.local/share/aitm/releases/aitm-tia/0.1.0` with a SHA256 manifest, source/tree, compatibility, and verification receipt. Different bytes are refused, and the installed version and artifact digest are read back. That is an independent private TIA release, separate from Core and with no public upload.
